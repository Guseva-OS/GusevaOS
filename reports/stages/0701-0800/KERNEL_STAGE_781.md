# Этап 781 — DEV-04: гостевой отказ Device-TLB descriptor без мутации

Дата: 28 ноября 2026 года  
Предэтапный Office Git snapshot: `ed3b66e29f98a35ade311d397407438d49928096`  
Control Center: `DEV-04-660`  
Результат: сборка и Intel q35/TCG QEMU acceptance PASS; DEV-04 остаётся частичным.

## Цель

Расширить Stage 780: проверить не только успешный GSL Device-TLB descriptor, но и отказ гостевого GSL-вызова на неверных аргументах без изменения QI ring.

## Реализация и приёмка

Перед публикацией корректного Device-TLB descriptor гость помещает sentinel-значения в свободный слот очереди и вызывает GSL-сериализатор с:

- чужим owner;
- устаревшим поколением handle;
- невыравненным IOVA;
- невыравненным адресом output buffer;
- output buffer внутри DMA registry.

Каждый вызов обязан вернуть отказ; после каждого вызова обе sentinel-qword сверяются с исходным содержимым. Затем валидные параметры строят descriptor из реестра, гость публикует его в QI ring и ждёт Device-TLB completion.

## Доказательства

- Сборка `python tools/host/build.py --out TEMP/stage781-vtd-device-tlb-refusal --iommu-test vtd-context-gsl-device-tlb --platform-case рабочий-стол` — PASS; 9 компонентов; EFI 2 176 000 байт, SHA-256 `627b66c4ed3d06a88b90400ef1630e0fbbe8de498b4cfed00013c6a0e5949294`.
- `python tools/host/qemu_acceptance.py --build TEMP/stage781-vtd-device-tlb-refusal --iommu-profile intel --timeout 90` — PASS, QEMU version not recorded (old qemu=16 was VT-d VER=0x10), q35/TCG, 128 МиБ, 1 CPU; guest execution PASS.
- `iommu-discovery-intel-report.json`: `invalid_requests_preserved_descriptor=true`; descriptor `0x0000010000000003`, SID `0x0100`, IOVA `0x07000000`; IOTLB WAIT предшествует Device-TLB, второй WAIT завершён `0x51490002`.
- Гостевой журнал содержит отдельный маркер успешной проверки отказов, ATS enable и завершённого Device-TLB WAIT. QEMU trace подтверждает порядок CC → IOTLB → WAIT → Device-TLB → WAIT; `qemu.stderr.log` пуст.
- EFI SHA-256 `627b66c4ed3d06a88b90400ef1630e0fbbe8de498b4cfed00013c6a0e5949294`; диск SHA-256 `ed54819c959866cfdfd5d61ceb63f47d9296e114cf61f8abd205b9894153ed57`.

## Границы результата

VT-d translation и PCI Bus Master выключены: передача реальных DMA-данных не выполнялась. Проверены программные отказы и QEMU notifier, не физический ATS/NIC. ITE/timeout, SMP и полная K8-регрессия остаются открытыми; DEV-04 не закрыт.

## Артефакты

Полный перечень 100 файлов, размеров и контрольных сведений: инвентарь этапа (материал в рабочем архиве). Сборка, журнал гостя, машинный отчёт, QI trace и snapshots находятся в `TEMP/stage781-vtd-device-tlb-refusal/` (около 47 MiB).
