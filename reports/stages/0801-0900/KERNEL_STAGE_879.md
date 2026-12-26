# Этап 879 — DEV-04: fail-closed при BDF вне PCI-диапазона

**Дата:** 30 ноября 2026 года  
**Результат:** PASS в свежем headless Intel q35/TCG QEMU; DEV-04-660 остаётся в работе.

## Предэтапный Office snapshot

`7db0d6f4ce582eeefd4681fb300fa5a1bc1af0df`, ветка `backup/stage-snapshots`, отправлен до изменений этапа 879.

## Проверка и результат

В owner-bound QI IQE recovery guest временно меняет поле BDF owner record на `0x10000` — значение за 16-битной границей PCI requester ID. Recovery отказывает до мутации runtime latch, FSTS/IQE, IQH/IQT, descriptor/WAIT slots и completion. Guest восстанавливает исходный BDF и проверяет readback. После этого действительный owner завершает recovery и WAIT.

`python -m py_compile tools/host/qemu_acceptance.py` — PASS. Свежая сборка — SUCCESS: `network-pci-lease`, 3 компонента, `vtd-dma-edu-owner-pin-finalize-qi-iqe`. Headless QEMU acceptance — PASS (`q35`, TCG, 128 MiB, 1 CPU). Host acceptance требует новые BDF markers; JSON подтверждает отказ, сохранение состояния, восстановление BDF, owner retry, `FSTS=0`, completion=1 и освобождение pin/domain после WAIT. Независимый filter-dump содержит ожидаемый 60-байтовый Ethernet-кадр.

EFI: 1 701 376 байт, SHA-256 `8d7998a76584d21ecf10fee6f0b4fa26e103a70e7688c5a32a8c614386271036`. Образ: 17 825 792 байта, SHA-256 `f644eac3b1735ffb8b0537ddaccfb0e90bcacd75f6cafad103eb58798505a3be`.

## Границы

Проверено только BDF вне диапазона. Корректный, но подменённый BDF и `owner status` остаются отдельными проверками. Это один UP Intel q35/TCG сценарий; полная K8 после тестовых изменений, физические NIC/IOMMU и SMP не проверялись. DEV-04 не закрыт.

## Файлы

| Путь | Назначение | Изменение / размер |
|---|---|---:|
| `src/kernel/core/platform_dma.gsl` | Гостевой отказ при BDF=0x10000, восстановление fixture и проверка состояния | +37 / −2 строки; 4 617 строк |
| `tools/host/qemu_acceptance.py` | Обязательные BDF markers и JSON evidence | +6 / −0 строк; 6 697 строк |
| `docs/stages/KERNEL_STAGE_879.md` | Этот отчёт | 38 строк |
| `docs/reports/control-center/DEV-04-QI-REGISTRY-BDF-879.md` | Краткая история карточки | 11 строк |
| `TEMP/stage879-bad-bdf/build/build-report.json` | Fingerprint сборки | 243 строки; 29 744 байта |
| `TEMP/stage879-bad-bdf/build/platform-report.json` | Результаты гостевой приёмки | 176 строк; SHA-256 `63bd91c7d5d18be3263fe2856b573b1a03b5f31747504b098b502c312cfbf324` |
| `TEMP/stage879-bad-bdf/build/iommu-discovery-intel-boot.log` | UART гостевого запуска | 465 строк; SHA-256 `a7991cadb3400b5c1963f568e042260db43fd9183f8874beb5e9332edf6383c1` |
| `TEMP/stage879-bad-bdf/build/e1000-tx.pcap` | Независимый захват кадра | 100 байт; один кадр 60 байт |
| `TEMP/stage879-bad-bdf/qemu-acceptance.log` | Итоговая host acceptance | 928 строк; SHA-256 `1956247b7db302102bd29c488d67e0d70e69befea430f5529f81176696e3c8f8` |
| `CHANGELOG.md` | История этапа 879 | обновлён |
| `docs/roadmap/KERNEL_CHECKLIST.md` | Этап 879 завершён; DEV-04 остаётся открытым | обновлён |
| `docs/roadmap/KERNEL_ROADMAP.md` | Текущая точка перенесена на этап 879 | обновлён |
| `work/control-center/offline-data.js`, `offline-state.js` | Автономные данные Control Center | генерируемые файлы, по 1 строке |
