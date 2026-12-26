# Этап 841 — DEV-04: IOVA mapping через аренду устройства

**Статус:** нативный GSL mapping path и целевой сценарий прошли; DEV-04 остаётся открытым.

## Изменение

Добавлен `dma_страницу_отобразить_по_аренде`: вызывающий задаёт generation-bound device lease, а не произвольный DMA-domain descriptor. Ядро проверяет владельца и PCI BAR identity, находит единственный подготовленный домен соответствующего owner+BDF и только затем вызывает транзакционный mapper страницы. Новый `dma_домен_подготовленный_по_аренде` намеренно принимает только домен в состоянии подготовки: отображение должно быть сформировано до QI-активации requester.

Для активного домена остаётся отдельный resolver этапа 840; новые отображения не добавляются в активный domain без отдельного invalidation lifecycle. Это сохраняет порядок «подготовить таблицы → отобразить страницы → активировать requester».

## Проверка

`python -X utf8 -m unittest tests.kernel.test_platform.PlatformTests.test_dma_domain_lifecycle` — **PASS**, 1/1 за 18.981 с. Проверены успешный lease-bound mapping до активации, запись ожидаемого leaf PTE, а также отказ без изменения таблиц при foreign owner, BDF mismatch, revoked lease и устаревшем поколении handle. Существующие native DMA-domain и fake-MMIO/QI сценарии этого теста также прошли.

GUI, Dev Shell и QEMU не запускались. Это нативный GSL/fake-MMIO сценарий, не CPL3 syscall, не production VT-d/QI runtime и не физическая DMA.

## Границы

Новый mapping helper пока не вызывается из runtime dispatcher; нет CPL3 DMA map/unmap syscall и общего production lifecycle для выделения/возврата PMM страниц с IOVA invalidation. DEV-04 остаётся частичным и открытым.

Предэтапный Office snapshot: `6986136837c37e7f1e4cff8223e15e285b1e861a`.

## Файлы

| Файл | Назначение | Строки; изменение относительно snapshot |
|---|---|---:|
| `src/kernel/core/platform_dma.gsl` | prepared owner/BDF resolver и mapping entry через lease | 2627; +62 |
| `tests/kernel/test_platform.py` | success/refusal проверки lease-bound mapping | 2334; +24 |
| `docs/stages/KERNEL_STAGE_841.md` | отчёт этапа | 21 |
| `docs/reports/control-center/DEV-04-DMA-LEASE-MAP-841.md` | история карточки DEV-04-660 | 7 |
| `CHANGELOG.md` | результат этапа | обновлён |
| `docs/roadmap/KERNEL_ROADMAP.md` | текущая точка | обновлена |
| `docs/roadmap/KERNEL_CHECKLIST.md` | актуальное состояние DEV-04 | обновлён |


