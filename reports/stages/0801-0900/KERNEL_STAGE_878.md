# Этап 878 — DEV-04: fail-closed при превышении ёмкости DMA registry slots

**Дата:** 30 ноября 2026 года  
**Результат:** PASS в свежем headless Intel q35/TCG QEMU; DEV-04-660 остаётся в работе.

## Предэтапный Office snapshot

`70352fa7acd6f7dabe4e72ae1f41680f1f27605c`, ветка `backup/stage-snapshots`, отправлен перед изменениями этапа 878.

## Проверка и результат

В owner-bound QI IQE recovery guest вычисляет вместимость реестра из размера буфера, временно записывает `slots=capacity+1` и вызывает recovery. До вызова фиксируются runtime latch, FSTS/IQE, IQH/IQT, descriptor/WAIT slots и completion. Guest подтверждает отказ и отсутствие мутаций, возвращает исходный slot count и проверяет readback. Затем только действительный owner выполняет recovery и WAIT.

`python -m py_compile tools/host/qemu_acceptance.py` — PASS. Свежая сборка — SUCCESS: профиль `network-pci-lease`, 3 компонента, `vtd-dma-edu-owner-pin-finalize-qi-iqe`. Headless QEMU acceptance — PASS (`q35`, TCG, 128 MiB, 1 CPU). Host отчёт требует все три новых UART markers и публикует JSON evidence. В этом же запуске действительный recovery завершился с `FSTS=0`, completion=1, pin/domain освобождены после WAIT. Независимый QEMU filter-dump захватил ожидаемый 60-байтовый Ethernet-кадр.

EFI: 1 699 328 байт, SHA-256 `99f604ef25e5228e2b790d273b97918a856b6acf7a1cfed7c7f4425bf17a43ba`. Образ: 17 825 792 байта, SHA-256 `6b82c905089d07063601a21db84ba97d2d25e6ca4f9207e6037c83d8169cbf41`.

## Границы

Проверено `slots=capacity+1` в одном UP Intel q35/TCG профиле. Вместе с этапом 877 теперь проверены ноль и превышение ёмкости; корректный диапазон полностью не перебран. Отдельно остаются BDF/owner status, полная K8 после тестовых изменений, физические NIC/IOMMU и SMP. DEV-04 остаётся открытым.

## Файлы

| Путь | Назначение | Изменение / размер |
|---|---|---:|
| `src/kernel/core/platform_dma.gsl` | Гостевой отказ при slots выше ёмкости и проверка отсутствия мутаций | +34 / −2 строки; 4 582 строки |
| `tools/host/qemu_acceptance.py` | Обязательные UART markers и JSON evidence для превышения ёмкости | +6 / −0 строк; 6 691 строк |
| `docs/stages/KERNEL_STAGE_878.md` | Этот отчёт | 38 строк |
| `docs/reports/control-center/DEV-04-QI-REGISTRY-CAPACITY-878.md` | Краткая история карточки | 11 строк |
| `TEMP/stage878-over-capacity/build/build-report.json` | Fingerprint сборки | 243 строки; 29 744 байта |
| `TEMP/stage878-over-capacity/build/platform-report.json` | Результаты гостевой приёмки | 173 строки; SHA-256 `6239225998dcfee10d321bb45f12e0ed9464d73c03a6a013e795e78d263f7032` |
| `TEMP/stage878-over-capacity/build/iommu-discovery-intel-boot.log` | UART гостевого запуска | 452 строки; SHA-256 `6982269ebefbf039880b97eb6321396cebea8eec6594a5730f74d5602f09243a` |
| `TEMP/stage878-over-capacity/build/e1000-tx.pcap` | Независимый захват кадра | 100 байт; один кадр 60 байт |
| `TEMP/stage878-over-capacity/qemu-acceptance.log` | Итоговая host acceptance | 912 строк; SHA-256 `fbc2fdf86334d038c0203ab71891787b2615186f05536f58a0fa1c90d9e529af` |
| `CHANGELOG.md` | История этапа 878 | обновлён |
| `docs/roadmap/KERNEL_CHECKLIST.md` | Этап 878 отмечен; родитель DEV-04 остаётся открытым | обновлён |
| `docs/roadmap/KERNEL_ROADMAP.md` | Текущая точка — этап 878 | обновлён |
| `work/control-center/offline-data.js`, `offline-state.js` | Автономные данные Control Center | генерируемые файлы, по 1 строке |
