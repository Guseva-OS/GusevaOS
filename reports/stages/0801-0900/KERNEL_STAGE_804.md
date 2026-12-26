# Этап 804 — DEV-04: общий fail-closed путь для bounded Device-TLB WAIT

**Результат:** PASS для test-only withheld-completion сценария через штатный bounded waiter; DEV-04 остаётся частичным и открытым.

## Задача и резерв

- Карточка Control Center: `DEV-04-660`.
- Предэтапный Office Git snapshot: `35b8a81bca8ffce607b93944063ff11ab27d1032`, ветка `office/backup/stage-snapshots`.
- Цель: проверять зависший Device-TLB WAIT тем же bounded polling loop, который используется обычным путём, и направлять исчерпание лимита в fail-closed quarantine без teardown.

## Реализация

- Профиль 44 по-прежнему намеренно удерживает публикацию `IQT`, но теперь входит в общий `iommu_gsl_qi_device_wait` вместо отдельного искусственного цикла.
- После исчерпания лимита штатный waiter переходит в `iommu_gsl_qi_timeout_expired`; далее GSL-домен карантинится, повторная активация и сериализация descriptor отклоняются без изменения sentinel.
- Контекст и mapping остаются закреплены, teardown и освобождение страниц не выполняются; PCI Bus Master выключен.
- Добавлен отдельный гостевой marker и host assertion, подтверждающие, что именно общий bounded waiter дошёл до timeout-handler.

## Проверки

- `py_compile` для `src/kernel/arch/x86_64/platform_codegen.py` и `tools/host/qemu_acceptance.py`: PASS.
- Свежая сборка: `python tools/host/build.py --iommu-test vtd-context-gsl-device-tlb-active-timeout --platform-case рабочий-стол --out work/stage804-device-tlb-common-wait-final` — PASS; 9 компонентов, EFI 2 183 168 байт, disk image 17 825 792 байта.
- Образ SHA-256: `c8ff3e6d7441bf9bd4fc12d48030394e9d16be09563a193ce7508d9553fb5971`; EFI SHA-256: `01fa31597f8d9de5f339eb395f2179a88c40e5edf4090092e38c68ecabe62f01`.
- Целевая приёмка `python tools/host/qemu_acceptance.py --build work/stage804-device-tlb-common-wait-final --iommu-profile intel --timeout 90`: PASS, QEMU 11.1.0, q35/TCG, 128 MiB, один CPU, headless.
- Гость записал markers общего bounded WAIT start → expiration → quarantine → reactivation refused → serializer refused. QMP подтвердил completion не наблюдался, сохранён прежний WAIT token `0x51490001`, domain status 3, active=0/quarantine=1; context и mapping сохранены, teardown=false, Bus Master=false.
- Свежая соседняя сборка `vtd-context-gsl-device-tlb-active-map` и headless QEMU acceptance на тех же исходниках прошли: PASS, image SHA-256 `deb9fdfccdbcf27dac86a48c98f1301925220c0f2a537222d53d079efd2740e1`.

## Границы результата

Это test-only сценарий с намеренно не опубликованным `IQT`. Он проверяет общий гостевой bounded wait и его fail-closed маршрут, но не доказывает аппаратный или QEMU-индуцированный VT-d ITE/timeout, реальную DMA или физическое устройство. Полная K8-регрессия не запускалась. DEV-04 не закрывать. Экранный стенд не запускался и изображения не просматривались.

## Изменённые и созданные файлы

Изменённые отслеживаемые файлы; добавленные/удалённые строки относительно предэтапного snapshot `35b8a81bca8ffce607b93944063ff11ab27d1032`:

- `src/kernel/arch/x86_64/platform_codegen.py` — общий bounded-wait timeout handler; +21/−8 строк.
- `tools/host/qemu_acceptance.py` — обязательный marker timeout-handler; +2/−1 строка.
- `docs/roadmap/KERNEL_CHECKLIST.md` — сводка, Stage 804 и критерий DEV-04; +3/−2 строки.
- `docs/roadmap/KERNEL_ROADMAP.md` — актуальная точка и журнал этапа; +2/−1 строки.
- `CHANGELOG.md` — запись этапа; +7/−0 строк.
- `docs/stages/KERNEL_STAGE_804.md` — этот отчёт; 53 строк, создан целиком.
- `docs/reports/control-center/DEV-04-QI-COMMON-WAIT-804.md` — отчёт карточки; 13 строк, создан целиком.

Ключевые файлы приёмки в `work/stage804-device-tlb-common-wait-final/`:

- `build-report.json` — метаданные сборки; 29 696 байт.
- `iommu-discovery-intel-report.json` — структурированный результат IOMMU; 2 933 байта.
- `vtd-device-tlb-timeout-qi-queue.bin` — QI ring snapshot; 4 096 байт.
- `vtd-device-tlb-timeout-qi-completion.bin` — WAIT completion word; 4 байта.
- `vtd-device-tlb-timeout-domain-registry.bin` — реестр доменов; 16 384 байта.
- `vtd-device-tlb-timeout-output.bin` — sentinel serializer; 16 байт.
- `qemu-vtd-qi.trace` — трасса QI; 5 919 байт. `qemu-vtd-qi.events` — события; 496 байт.

Базовая сборка `build.py` сообщает `boot_test=not run by build.py`; гостевой QEMU acceptance выше выполнен отдельно.
