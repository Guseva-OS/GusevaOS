# Этап 782 — DEV-04: Device-TLB invalidation при активном VT-d translation

Дата: 28 ноября 2026 года  
Предэтапный Office Git snapshot: `a4672b993f2e63191ed94f92940a4941459b2a62`  
Control Center: `DEV-04-660`  
Результат: свежая сборка и Intel q35/TCG QEMU acceptance PASS; DEV-04 остаётся частичным.

## Цель

Проверить, что уже построенный GSL-контекст requester и GSL-очередь invalidation выполняют ATS Device-TLB invalidation при включённом VT-d translation, а затем проходят упорядоченную очистку.

## Реализация и приёмка

Для профиля `vtd-context-gsl-device-tlb-active` GSL создаёт root/context/page-root для requester `01:00.0` (SID `0x0100`). Гость проверяет реальные записи таблиц, оставляет second-level root пустым и держит PCI Bus Master выключенным. После проверок отказа он включает translation, повторно включает QI с сохранением TE, выполняет Device-TLB descriptor и WAIT, затем отключает ATS, VT-d translation и QI.

- Свежая EFI-сборка: `build_status=success`, размер `2,176,512` байт, SHA-256 `82731194ebb40226b83dd30d70652b4d8128f08b34fdce18fd556fe4f7d68521`.
- Intel q35/TCG QEMU acceptance: PASS; 16 проверок, 128 МиБ, 1 CPU.
- Отчёт IOMMU: Device-TLB результат `PASS`; `translation_enabled_during_device_tlb=true`; `qi_completion=0x51490002`; после cleanup `translation_enabled_after_cleanup=false`, ATS выключен, Bus Master не включался.
- QMP snapshots подтверждают опубликованный root entry, context entry для DID 1 и пустой second-level root (0 present entries).
- Гостевой журнал подтверждает `QIES=1 TE=1` во время completion, отсутствие `ITE/IQE`, последующее выключение ATS, `TE=0` и выключение QI.
- QEMU stderr пуст.

Артефакты и контрольные суммы перечислены в инвентаре (материал в рабочем архиве).

## Границы результата

Проверен ограниченный Intel VT-d/ATS сценарий в QEMU q35/TCG на одном CPU. Второй уровень трансляции намеренно пуст; PCI Bus Master выключен, реальные DMA-данные не передавались. Это не закрывает DEV-04, физический NIC/ATS, ITE/timeout lifecycle, конкурентный SMP или общую K8-регрессию.
