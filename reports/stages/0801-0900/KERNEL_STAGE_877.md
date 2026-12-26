# Этап 877 — DEV-04: fail-closed при нулевом числе DMA registry slots

**Дата:** 30 ноября 2026 года  
**Результат:** PASS в свежем headless Intel q35/TCG QEMU; DEV-04-660 остаётся в работе.

## Предэтапный Office snapshot

`ab89883a2121b8d985d0418f00985940e9e8e27c`, ветка `backup/stage-snapshots`, отправлен до изменений этапа 877.

## Проверка и результат

В действующем owner-bound QI IQE recovery-сценарии guest временно устанавливает `registry.slots=0` и вызывает recovery. До попытки сохранены runtime latch, FSTS/IQE, IQH/IQT, оба descriptor/WAIT slots и completion. Попытка отказала; все перечисленные значения остались прежними. Затем guest вернул исходный slot count и проверил readback. Только после этого корректный owner выполнил recovery и WAIT.

`python -m py_compile tools/host/qemu_acceptance.py` — PASS. Свежая сборка — SUCCESS: Intel QEMU `network-pci-lease`, 3 компонента, сценарий `vtd-dma-edu-owner-pin-finalize-qi-iqe`. Headless QEMU acceptance — PASS (`q35`, TCG, 128 MiB, 1 CPU). JSON и обязательные UART markers подтверждают zero-slot refusal, отсутствие мутаций, восстановление исходного счётчика, успешный owner retry, `FSTS=0`, completion=1 и освобождение pin/domain только после WAIT. Независимый filter-dump содержит ровно один ожидаемый Ethernet-кадр размером 60 байт.

EFI: 1 698 304 байта, SHA-256 `027a998ad0d7123bf42cc30880a92a4a732118d632f87e2dc940e013452ff537`. Образ: 17 825 792 байта, SHA-256 `aa57be21c5fe40e941bd2c9b79a303f61231be3531d8b4ec0d237c66f53fd16a`.

## Границы

Проверено значение `slots=0` в одном UP Intel q35/TCG сценарии. Верхняя граница слотов, размер/ёмкость реестра, BDF и owner status требуют отдельных проверок. Полная K8 после серии тестовых изменений, физический VT-d/NIC и SMP не проверялись; DEV-04 не закрыт.

## Файлы

| Путь | Назначение | Изменение / размер |
|---|---|---:|
| `src/kernel/core/platform_dma.gsl` | Гостевой отрицательный сценарий нулевого slot count и проверка read-only отказа | +34 / −2 строки; 4 550 строк |
| `tools/host/qemu_acceptance.py` | Обязательные UART markers и JSON evidence для slot count | +6 / −0 строк; 6 685 строк |
| `docs/stages/KERNEL_STAGE_877.md` | Этот отчёт | 40 строк |
| `docs/reports/control-center/DEV-04-QI-REGISTRY-SLOTS-877.md` | Краткая история карточки | 11 строк |
| `docs/stages/KERNEL_STAGE_876.md` | Исправление инвентаря фактической длины отчётов 876 | 2 строки исправлены на месте; значения 39 и 11 вместо ошибочных 28 и 8 |
| `TEMP/stage877-zero-slots/build/build-report.json` | Fingerprint и параметры сборки | 243 строки; 29 744 байта |
| `TEMP/stage877-zero-slots/build/platform-report.json` | Гостевые результаты | 170 строк; SHA-256 `7b574d49834ceab2874068fd23f52f3b1cad6e3f4dcabd912947a1c174c226d7` |
| `TEMP/stage877-zero-slots/build/iommu-discovery-intel-boot.log` | UART гостевого запуска | 439 строк; SHA-256 `d4a9697a0d4fee523245f15aafe40cd1bf0aefef58444191450753cf8d5fd6d5` |
| `TEMP/stage877-zero-slots/build/e1000-tx.pcap` | Независимый захват кадра | 100 байт; один кадр 60 байт |
| `TEMP/stage877-zero-slots/qemu-acceptance.log` | Итоговая host acceptance | 896 строк; SHA-256 `d30ed85fbbf4d3069eeaa843dc5ecf795a17077f3628e67f391425cce03aedd7` |
| `CHANGELOG.md` | История этапа 877 | обновлён |
| `docs/roadmap/KERNEL_CHECKLIST.md` | Этап 877 завершён; родительский DEV-04 открыт | обновлён |
| `docs/roadmap/KERNEL_ROADMAP.md` | Текущая точка перенесена на этап 877 | обновлён |
| `docs/reports/control-center/DEV-04-QI-REGISTRY-SLOTS-877.md` | Отчёт к активной карточке DEV-04-660 | 10 строк |
| `work/control-center/offline-data.js`, `offline-state.js` | Автономные данные Control Center | генерируемые файлы, по 1 строке |
