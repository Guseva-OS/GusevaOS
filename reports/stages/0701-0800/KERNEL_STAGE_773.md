# Этап 773 — DEV-04: гостевой IQE с PMM-backed PT pool через границу PDE

**Дата:** 28 ноября 2026 года  
**Статус:** целевой критерий Stage 773 проверен свежей Intel q35/TCG QEMU-сборкой; DEV-04 остаётся частичным.

## Цель и результат

Связать реальный в гостевом профиле EDU requester `00:04.0` с page-table tree и leaf PT pool, выделенными из PMM, затем проверить отказ инвалидации и карантин. Сценарий прошёл через две PDE: обе PTE после teardown очищены. При IQE контекст и DMA-ресурсы не освобождены частично: `pmm_pt_pool_bitmap=3`, все пять PT и три data-страницы остаются выделенными, registry status — `quarantined`.

## Проверки

- `python tools/host/build.py --platform-case рабочий-стол --iommu-test vtd-dma-gsl-pmm-iqe-pool --out TEMP/stage773-vtd-dma-gsl-pmm-iqe-pool` — PASS; fingerprints изменённых исходников совпадают.
- `python tools/host/qemu_acceptance.py --build TEMP/stage773-vtd-dma-gsl-pmm-iqe-pool --iommu-profile intel --timeout 120` — PASS; QEMU version not recorded (old qemu=16 was VT-d VER=0x10), q35; `interactive-report.json` сообщает `result=PASS`.
- `iommu-discovery-intel-report.json`: `edu_dma_isolation`, `cross_table_dma_mapping`, `pmm_dma_iqe_quarantine` — PASS; две таблицы второго уровня, PTE нулевые после unmap, все PT/data кадры удержаны при IQE.
- EFI: 2 166 272 байта, SHA-256 `ba371d96ad916ea5b0373b75f91df4b133ba35ec9987431d7704e04126da2ff7`. Образ: 17 825 792 байта, SHA-256 `d22d5aa4f502b70a4ea92427436b71a669b056181186b52bb10f55b637bdcbca`.

## Границы

Проверен эмулируемый QEMU EDU requester, а не физическая NIC или физический DMA. Не проверены произвольные multi-requester recovery, ITE/timeout, SMP и полная K8-регрессия. DEV-04 остаётся открытым. Интерактивный `TEMP/demo-active` не менялся.

## Подробный отчёт и артефакты

Подробная таблица исходников с изменениями строк, отчёт CRM и SHA находятся в отчёте DEV-04-660 (материал в рабочем архиве). Все **111** файлов сборки перечислены в инвентаре (материал в рабочем архиве).

Предэтапный Office Git snapshot: `b21b4f33d7668cea166be48cbc54489af5daaad2` (`backup/stage-snapshots`).
