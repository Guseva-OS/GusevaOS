# Этап 780 — DEV-04: GSL Device-TLB descriptor из DMA-реестра

Дата: 28 ноября 2026 года  
Предэтапный Office Git snapshot: `8be6560ae83be15584230d03c6a8ca7150819256`  
Control Center: `DEV-04-660`  
Результат: целевые Native и Intel q35/TCG QEMU-проверки PASS; DEV-04 остаётся частичным.

## Цель

Убрать hard-coded SID и IOVA из гостевого теста Device-TLB invalidation. Формировать дескриптор через GSL DMA-реестр: requester BDF берётся из зарегистрированного домена, а сериализатор проверяет владельца, handle, состояние, IOVA и буфер вывода.

## Реализация

- Добавлено GSL-действие `dma_device_tlb_описатель_построить`. Оно допускает только валидный домен, точное поколение handle, владельца, выровненный IOVA и безопасный 16-байтовый output buffer; при отказе буфер не меняется.
- QEMU-профиль Stage 780 инициализирует тот же реестр, регистрирует requester `01:00.0`, получает handle и использует GSL-сериализатор для записи в QI ring.
- Исправлено размещение SID в descriptor: для Device-TLB он располагается в битах 47:32. QEMU сначала отклонил прежнее смещение как `reserved nonzero`; корректный формат прошёл гостевую проверку.
- После вызовов GSL QI ring base перечитывается из RIP-relative адреса, поскольку временный регистр `r10` caller-saved.

## Доказательства

- Focused Native harness: `GUSEVA_PLATFORM_DMA_MULTI_REQUESTER_ONLY=1 python -m unittest discover -s tests/kernel -p test_platform.py -k common_objects_and_devices -v` — 1/1 PASS. Подтверждены SID из requester `00:05.0`, отказ чужому owner, невыравненному IOVA и alias output buffer без мутации.
- Сборка `python tools/host/build.py --out TEMP/stage780-vtd-device-tlb-gsl --iommu-test vtd-context-gsl-device-tlb --platform-case рабочий-стол` — PASS; 9 компонентов; EFI 2 175 488 байт, SHA-256 `77dc7e6bf2338839ad23cc5896c26c340cd03f2ab1d154d0d2e3593114ca0635`.
- `python tools/host/qemu_acceptance.py --build TEMP/stage780-vtd-device-tlb-gsl --iommu-profile intel --timeout 90` — PASS, QEMU version not recorded (old qemu=16 was VT-d VER=0x10), q35/TCG, 128 МиБ, 1 CPU, guest execution PASS.
- `iommu-discovery-intel-report.json`: GSL Device-TLB descriptor `0x0000010000000003`, SID `0x0100`, IOVA `0x07000000`; первый IOTLB WAIT предшествует Device-TLB, второй WAIT завершён с `0x51490002`.
- QEMU trace подтвердил CC → IOTLB → WAIT → Device-TLB → WAIT. `qemu.stderr.log` пуст. EFI образ SHA-256 `77dc7e6bf2338839ad23cc5896c26c340cd03f2ab1d154d0d2e3593114ca0635`; disk image SHA-256 `db3669414c822ac1102d0149264740494ce516ecf950e0e9b49ed0a6af910b58`.

## Границы результата

Это гостевая проверка сериализации и QEMU Device-IOTLB notifier. VT-d translation и PCI Bus Master оставались выключены; реальная DMA, физический ATS/NIC, ITE/timeout, SMP и полная K8-регрессия не проверялись. DEV-04 остаётся частичным.

## Изменённые файлы и артефакты

Подробный перечень создаваемых отчётов, исходников и машинных артефактов, их назначение и размеры: инвентарь Stage 780 (материал в рабочем архиве).
