# Этап 910 — DEV-04: повторная production E1000 RX/UDP DMA-приёмка

**Дата:** 1 декабря 2026 года  
**Статус:** PASS для целевого Intel q35/TCG QEMU E1000e профиля на текущем исходном дереве. DEV-04 остаётся открытым.  
**Предэтапный Office Git snapshot:** `883ecf4ce7e9af5c80143eefcd6e44949f4377b1`.

## Цель

Повторить на текущем ядре end-to-end production DMA сценарий после последних изменений и K8-проверки этапа 907: CPL3 E1000e драйвер, owner-bound VT-d pin/domain, TX и многокадровый RX, доставка UDP в отдельный CPL3 listener и QI-gated teardown.

## Проверки

```powershell
python -X utf8 tools/host/build.py --iommu-test vtd-dma-e1000-rx-multi --platform-case network-pci-lease --out TEMP/stage910-e1000-current
python -X utf8 tools/host/qemu_acceptance.py --build TEMP/stage910-e1000-current --iommu-profile intel --timeout 120
```

Сборка и QEMU acceptance прошли. Платформа: QEMU 11.1.0, q35/TCG, 128 MiB, один CPU. Образ SHA-256 `a646c572104286104c22579ead532f9e06e65d5018554088b419d04ac898a995`.

## Подтверждённое исполнение

- Host platform report — `PASS`; CPL3 DMA domain/pin подготовлены, VT-d translation включён для тестового owner-bound домена.
- E1000 TX: два descriptor завершены, два независимо захваченных 60-байтовых Ethernet кадра `GUSEVA865-PRODUCTION-DMA-TX`; PCI Bus Master включён только на время передачи и затем отключён.
- E1000 RX: получены три 60-байтовых UDP кадра; разные source ports `49152`, `49153`, `49154` доставлены в CPL3 listener. Гостевой маркер `NET-900PASS` подтверждён.
- Teardown: requester остановлен, QI WAIT завершён, IOVA mapping снят до pin release; устаревшие/поддельные handles отклонялись. DMA reaper подтвердил пустой pin ledger; `faults=0`, возвращено 55 страниц.
- В том же boot: PCI MMIO lease/readback и ограничения owner проверены; Bus Master lockdown — 7/7 функций, ошибок readback 0.

## Граница

Это повторная программная приёмка эмулируемого E1000e и Intel VT-d на одном CPU, а не физическая NIC/IOMMU-проверка. QEMU не подтверждает аппаратные VT-d QI отказы и физический DMA teardown. Исходники на этапе не менялись; DEV-04 и этап 864 остаются незакрытыми до оставшихся физических критериев. SMP вне UP-контракта.

## Артефакты

Полные отчёты и исходные логи: `TEMP/stage910-e1000-current/`, в том числе `platform-report.json`, `interactive-report.json`, `boot.log`, `iommu-discovery-intel-report.json`, `qemu-vtd-qi.trace`, `e1000-tx.pcap`, `screen.png`.

