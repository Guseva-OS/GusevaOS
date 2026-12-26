# Этап 779 — DEV-04: гостевая Device-TLB invalidation через VirtIO ATS

Дата: 28 ноября 2026 года  
Предэтапный Office Git snapshot: `a932c96e1b09cf4f9b55cec53be65d7a0591b6a4`  
Control Center: `DEV-04-779`  
Результат: целевой гостевой сценарий PASS; DEV-04 остаётся частичным.

## Цель и реализация

Проверить ранее отсутствовавший гостевой путь Device-TLB invalidation через Intel VT-d QI. В QEMU endpoint VirtIO ATS размещён за PCIe root-port как requester `01:00.0`, поскольку на корневой шине эта модель устройства не предоставляет ATS extended capability. Гость динамически читает и включает PCIEXBAR, находит ATS capability в ECAM, устанавливает ATS Control.Enable, а затем публикует Device-TLB descriptor с SID `0x0100` после завершённого context-cache/IOTLB invalidation и первого WAIT.

Проверка завершает второй WAIT с токеном `0x51490002`. Тестовый профиль не включает VT-d translation и PCI Bus Master: он проверяет выдачу descriptor, обработку Device-IOTLB notifier в QEMU, ход очереди и completion без реальной DMA-передачи.

## Доказательства

- Изолированная сборка `python tools/host/build.py --out TEMP/stage779-vtd-device-tlb --iommu-test vtd-context-gsl-device-tlb --platform-case рабочий-стол` — PASS; 9 компонентов, EFI 2 173 952 байта, SHA-256 `fc746de05aa4b1f75974dd9058811d0663cf0d7846758b1a01ca02b833d8f8b7`.
- `python tools/host/qemu_acceptance.py --build TEMP/stage779-vtd-device-tlb --iommu-profile intel --timeout 90` — PASS на QEMU version not recorded (old qemu=16 was VT-d VER=0x10), q35/TCG, 128 МиБ, один CPU; guest execution PASS, код завершения 7301, CPU не остановлен.
- Машинный отчёт `TEMP/stage779-vtd-device-tlb/iommu-discovery-intel-report.json`: `gsl_device_tlb_invalidation.result=PASS`, requester BDF `01:00.0`, SID `0x0100`, ATS включён гостем, `iotlb_wait_precedes_device_tlb=true`, `device_tlb_wait_completed=true`, completion `0x51490002`, translation и Bus Master выключены.
- QMP подтвердил root/context entries для bus 1 и отдельный 4-КиБ QI ring. `qemu-vtd-qi.trace` показывает последовательность context-cache → IOTLB → WAIT → Device-TLB SID `0x0100` → WAIT; snapshots очереди и completion сохранены в том же каталоге.
- Сгенерированный гостевой журнал содержит `IOMMU TEST PASS: Device-TLB descriptor and second WAIT completed; QIES=1 TE=0; ITE/IQE clear`.

## Ограничения

Это приёмка descriptor и QEMU notifier, не реальная NIC DMA и не доказательство аппаратного ответа физического ATS-устройства. Translation и Bus Master оставались выключенными. Реальный ITE/timeout, физическая сеть, SMP и полная K8-регрессия не проверены; DEV-04 остаётся частичным.

## Артефакты

- Сборка и гостевые/QMP данные: `TEMP/stage779-vtd-device-tlb/`.
- Файлы этапа и текущие размеры исходников перечислены в инвентаре Stage 779 (материал в рабочем архиве).
