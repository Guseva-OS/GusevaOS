# Этап 749 — DEV-04: отказ гостевой DMA-карты на занятую IOVA

**Дата:** 27 ноября 2026 года  
**Результат:** PASS в QEMU test-only профиле `vtd-dma-gsl-page`; DEV-04 остаётся частичным.

## Цель

После штатного GSL отображения read-only и read/write страниц повторно запросить уже занятую read-only IOVA, передав иной физический адрес и права read/write. Гость должен отказать до изменения таблиц.

## Изменение

В test-only ветке `iommu_test_mode == 31` после двух успешных отображений GSL получает `dma_страницу_отобразить` для уже занятой IOVA `0x07000000` с альтернативной физической страницей и правами `7`. Возвращённый отказ обязателен. Затем GSL повторно читает оба leaf entry и сравнивает их с исходными значениями; только неизменность обеих записей позволяет продолжить обычную QI/DMA-приёмку. Неожиданный успех либо изменение leaf entry останавливает сценарий до включения DMA-трансляции.

Host acceptance требует отдельный гостевой маркер отказа и неизменности таблицы. Его дополнительно сопоставляет финальный QMP snapshot с ожидаемыми RO/RW entries; ранее проверенные DMA denial, invalidation и teardown остаются обязательными.

## Проверки

- Target build: `python tools/host/build.py --iommu-test vtd-dma-gsl-page --platform-case 'рабочий-стол' --out TEMP/stage749-final` — **PASS**, 9 компонентов; EFI 2 106 880 байт SHA-256 `ac2b997cb6949884291198f2a03150ea69cdc28f3bebcf0acb564c0b3bc65f2d`; disk 17 825 792 байта SHA-256 `c48fffea2a6ac24bb194a0e8a194387ef839964acaf85cc7ba00b348f57ccc89`.
- Целевой QEMU acceptance — **PASS**, q35/TCG, 128 MiB, 1 vCPU. Гостевой marker `DMA: GSL duplicate IOVA rejected; leaf table unchanged` подтверждён в `boot.log`. QEMU acceptance сверил финальные leaf entries по QMP, trace подтвердил invalidation/WAIT, отказ DMA write и cleanup; registry после сценария active=0/quarantined=1/released=1.
- В том же QEMU запуске обычный desktop lifecycle, передача UART-пакета, READY мыши и доставка события ввода также прошли.
- Предэтапный Office Git snapshot: `3ef81ebbcf8f5d475aef323023921cf09e592876`.

## Границы

Это одна отрицательная guest-проверка GSL mapper на test-only EDU. Не реализованы production DMA buffer/IOVA allocator, отдельный unmap одного mapping, несколько requesters и аппаратный timeout/ITE recovery. Физическая NIC, её Bus Master/DMA и packet RX/TX не включались; полная K8-регрессия не выполнялась. DEV-04 и UI-09 остаются открытыми.

## Артефакты

- Целевой QEMU: `TEMP/stage749-final/boot.log`, `interactive-report.json`, `iommu-discovery-intel-report.json`, `qemu-vtd-qi.trace`, `qemu-vtd-qi.events`, QMP page/registry snapshots и `screen.png`.
- Полный список созданных файлов: инвентарь Stage749 (материал в рабочем архиве).
- Отчёт Control Center: DEV-04 — отказ конфликтующей IOVA, Stage 749 (материал в рабочем архиве).
- Изменения кода и документации: `kernel.gsl` +13/−1, `qemu_acceptance.py` +2, checklist +4/−3, roadmap +2/−1, changelog +6 строк относительно предэтапного снимка. Отчёт карточки содержит полный перечень путей и назначение файлов.
