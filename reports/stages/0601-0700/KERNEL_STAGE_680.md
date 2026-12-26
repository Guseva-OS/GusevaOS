# Этап 680 — DEV-04: VT-d QI IQE и изоляция тестового устройства

**Статус: PASS в узком QEMU EDU-профиле. DEV-04 остаётся частичным.**

## Цель и критерий

Проверить реакцию ядра на настоящий для модели QEMU Queue Invalidation Error (IQE): после отказа дескриптора нельзя продолжать DMA от тестового устройства, очищать sticky IQE или вслепую публиковать новые команды очереди. Проверка ограничена одним EDU requester `00:04.0` и не является общей политикой восстановления IOMMU.

## Результат

Профиль `vtd-dma-edu-qi-iqe` (режим 23) опубликовал IOTLB invalidation descriptor с ненулевым зарезервированным старшим полем (`high=0x800`, `low=0x12`). QEMU обработал включение QI и установку tail, оставил head на нуле и сообщил IQE при обработке недопустимого descriptor. Гостевое ядро обнаружило IQE, отключило PCI Bus Master только у EDU, сохранило глобальные Translation Enable (TES) и QI Enable (QIES), оставило IQE зафиксированным и прекратило работу с очередью. Новых DMA-трансляций после ошибочного descriptor в trace нет.

## Проверки и доказательства

- Предэтапный Office Git snapshot: `bf8ac761a111fb937e2219b687f8a9fdf89a8b9` (`680 — DEV-04 VT-d queued invalidation IQE containment`).
- Свежая сборка и QEMU acceptance профиля `vtd-dma-edu-qi-iqe`: PASS, QEMU version not recorded (old qemu=16 was VT-d VER=0x10), q35/TCG/UEFI, 128 MiB, 1 CPU.
- Гостевой журнал: `IOMMU TEST PASS: QI IQE fail-closed; EDU Bus Master disabled; IQE retained`.
- QEMU trace: `vtd_inv_qi_enable enabled 1`, `vtd_inv_qi_tail write tail 2`, `vtd_inv_qi_head read head 0`, затем `vtd_inv_desc ... high 0x800 low 0x12`; после этого DMA translation отсутствует.
- Независимо снятые QMP-данные: input `GUSE` сохранён (`vtd-edu-input.bin`, 4 байта), target остался `0xdeadbeef` (`vtd-edu-target.bin`, 4 байта), completion word `0` (`vtd-edu-qi-completion.bin`, 4 байта); снимок очереди `vtd-edu-qi-queue.bin` — 4096 байт.
- Успешный queued-invalidation профиль 21 собран заново и прошёл QEMU acceptance: PASS; образ SHA-256 `96fd07e7e20afe1adbf57c42b75783bf29515343d90d8fbac60b5f9c9fb34ae1`.
- Основной образ этапа 680: EFI 1,344,512 байта, SHA-256 `aef2918b3fd58619786c40213a7c11e82b89d53b12d1e3f7d833b73c5c889ca6`; образ 17,825,792 байта, SHA-256 `382c5395dd47536e7db9657818ffd4351f64b66bd229414cccd1a99ac88a836b`.
- Относительно предэтапного snapshot изменения реализации: `platform_codegen.py` +49/−5 строк, `build_impl.py` +4/−2, `qemu_acceptance.py` +29/−8. Новых runtime/source-файлов этап не добавляет; добавлены отчёт, запись журнала, обновления плана и инвентарь артефактов.

## Границы

Это тестовое создание IQE через недопустимый descriptor в QEMU, а не случайный аппаратный отказ. Проверена изоляция одного EDU requester; ядро намеренно не выключает весь IOMMU, чтобы не утверждать общую стратегию восстановления и не ломать прочие DMA-домены. Не проверены общий failover/перезапуск IOMMU, очередь с несколькими производственными клиентами, production DMA domains/allocator, реальные hardware timeout/ITE, K8-регрессия и физическое оборудование. DEV-04 и KERNEL 1.0 не закрыты.

## Файлы этапа

| Файл | Назначение | Строк |
|---|---|---:|
| `src/kernel/arch/x86_64/platform_codegen.py` | QI IQE containment в kernel codegen | Изменён существующий файл |
| `tools/host/build_impl.py` | test-only профиль/режим 23 | Изменён существующий файл |
| `tools/host/qemu_acceptance.py` | acceptance и проверки IQE/QMP/trace | Изменён существующий файл |
| `docs/stages/KERNEL_STAGE_680.md` | Отчёт этого этапа | 40 строк |
| `docs/reports/control-center/DEV-04-VTD-QI-IQE-680.md` | Сводка для Control Center | 18 строк |
| `TEMP/stage680-artifact-inventory.md` | Список проверяемых артефактов | 27 строк |

Относительно предэтапного snapshot журнал изменён на +4 строки, roadmap на +1, checklist на +2/−2 строки. Реализация: +82/−15 строк в трёх существующих исходниках/инструментах; дополнительных исходников этап не создаёт.

