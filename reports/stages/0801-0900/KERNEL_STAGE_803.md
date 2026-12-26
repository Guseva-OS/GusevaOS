# Этап 803 — DEV-04: ограничение зависшего QI WAIT и карантин GSL-домена

**Результат:** PASS для test-only сценария с намеренно не опубликованным завершением; DEV-04 остаётся открытым.

## Резерв и карточка

- Предэтапный Office snapshot: `6381ae5c00fb2fd11e4425a66d7b1219ef9bd20c` (`office/backup/stage-snapshots`).
- Карточка Control Center: `DEV-04-803`.

## Что сделано

- Добавлен тестовый профиль 44 `vtd-context-gsl-device-tlb-active-timeout` в цепочку EFI/GSL и host acceptance.
- На активном GSL-домене подготовлены Device-TLB descriptor и финальный WAIT, но тест намеренно не публикует IQT. Ограниченный guest polling завершается; домен переводится в карантин.
- Повторная активация и сериализация Device-TLB descriptor для quarantined domain отклоняются. Проверено отсутствие мутации выходного sentinel.
- Контекст, page root и IOVA mapping сохранены; teardown не выполняется. Bus Master остаётся выключен.

## Проверки

- Сборка: `python tools/host/build.py --iommu-test vtd-context-gsl-device-tlb-active-timeout --platform-case рабочий-стол --out work/stage803-device-tlb-timeout` — PASS; EFI PE32+, SHA-256 образа `b55d35f93d9fccefb401c9205b5359a182e523f0d2341f08b029a67049e574ee`.
- Целевая приёмка: `python tools/host/qemu_acceptance.py --build work/stage803-device-tlb-timeout --iommu-profile intel --timeout 90` — PASS, QEMU 11.1.0, q35/TCG, 128 MiB, один CPU, headless.
- Итог профиля: `PASS_TEST_ONLY_WITHHELD_COMPLETION`; WAIT completion не наблюдался, сохранён последний подтверждённый токен `0x51490001`; domain status `3`, активных доменов `0`, в карантине `1`; context/mapping сохранены, teardown отсутствует.
- QMP/trace snapshots: `vtd-device-tlb-timeout-qi-queue.bin`, `vtd-device-tlb-timeout-qi-completion.bin`, `vtd-device-tlb-timeout-domain-registry.bin`, `vtd-device-tlb-timeout-output.bin`, `qemu-vtd-qi.trace`. Очередь не продвинута к намеренно не опубликованной работе; completion sentinel не изменён; output sentinel сохранён.
- Соседний профиль Stage 784 (`vtd-context-gsl-device-tlb-active-map`) повторно прошёл QEMU acceptance на текущем дереве: PASS.
- Интерактивный пакетный smoke в отчёте сборки также PASS, но GUI/Dev Shell не открывался; визуальная проверка не выполнялась.

## Границы результата

Это проверка **test-only withheld completion**: гость намеренно не публикует IQT. Это доказывает ограниченный polling и консервативное удержание ресурсов, но **не** является аппаратным или QEMU-индуцированным VT-d ITE/timeout. Реальная DMA и физическое устройство не проверялись. Общая K8-регрессия не запускалась. Этап добавляет один критерий DEV-04, но не закрывает DEV-04.

## Артефакты

- Сборка и QEMU-артефакты: `work/stage803-device-tlb-timeout/`.
- Соседняя regression: `work/stage803-neighbor/`.

## Изменённые и созданные файлы

Для изменённых отслеживаемых файлов указаны добавленные/удалённые строки относительно предэтапного snapshot `6381ae5c00fb2fd11e4425a66d7b1219ef9bd20c`:

- `src/kernel/arch/x86_64/platform_codegen.py` — профиль 44 и guest timeout/quarantine сценарий; +184/−18.
- `tools/host/build_impl.py` — имя и номер профиля сборки; +3/−2.
- `tools/host/qemu_acceptance.py` — проверки QMP, реестра, очереди и маркеров; +97/−9.
- `src/kernel/core/kernel.gsl` — разрешение профиля 44 в startup path; +7/−7.
- `src/boot/uefi/x86_64/uefi_entry.S` — передача таблиц профилю 44; +2/−2.
- `docs/roadmap/KERNEL_CHECKLIST.md` — сводка и запись этапа 803; +3/−2.
- `docs/roadmap/KERNEL_ROADMAP.md` — актуальная точка и история этапа; +2/−0.
- `CHANGELOG.md` — запись этапа 803; +7/−0.
- `docs/stages/KERNEL_STAGE_803.md` — отчёт этапа; 52 строки, создано целиком.
- `docs/reports/control-center/DEV-04-QI-NOCOMPLETION-803.md` — отчёт карточки Control Center; 29 строк, создано целиком.

Ключевые QEMU-артефакты из `work/stage803-device-tlb-timeout/` (размеры в байтах): `iommu-discovery-intel-report.json` — 2933, структурированный результат; `vtd-device-tlb-timeout-qi-queue.bin` — 4096, снимок QI-кольца; `vtd-device-tlb-timeout-qi-completion.bin` — 4, токен WAIT; `vtd-device-tlb-timeout-domain-registry.bin` — 16384, реестр доменов; `vtd-device-tlb-timeout-output.bin` — 16, sentinel serializer; `qemu-vtd-qi.trace` — 5919, трасса QI; `qemu-vtd-qi.events` — 496, события QI.

Повторный расчёт изменённых файлов: базовый snapshot Stage 803 использован только для подсчёта; незатронутые pre-existing изменения проекта в список этапа не включались.
