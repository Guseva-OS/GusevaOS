# Этап 771 — DEV-04: выделение DMA page tables из PMM-пула

**Дата:** 28 ноября 2026 года  
**Статус:** ограниченный lifecycle PT-пула прошёл Native и два Intel QEMU-профиля; DEV-04 остаётся частичным.

## Цель и результат

Добавлены GSL-действия для выдачи и освобождения leaf page table из заранее переданного непрерывного PMM-пула. Перед публикацией PDE таблица обнуляется; повторный запрос того же IOVA возвращает ту же таблицу без повторной выдачи. Отказы закрыты при исчерпании пула, занятой/несвязанной PDE и обнаружении alias на ту же PT в другом PDE. Освобождение требует неактивный quarantined/detached domain и подтверждённую инвалидацию; непустая PT, двойное освобождение, адресное переполнение и пересекающиеся управляющие диапазоны отклоняются без мутации.

## Проверки

- `python -m py_compile tests/kernel/test_platform.py` — PASS.
- `python -m unittest tests.kernel.test_platform.PlatformTests.test_pmm_dma_mapping_quarantine_unmap_and_return` — PASS, 1/1. Проверены выдача двух PT, zero-before-publish, idempotence, alias refusal без мутации, exhaustion, отказ принимать неизвестную PDE, активный-domain отказ, quarantine/invalidation gate, безопасное освобождение и double-free refusal.
- `TEMP/stage771-vtd-dma-gsl-pmm-teardown`: сборка PASS; Intel q35/TCG QEMU acceptance PASS. Гостевой маркер подтвердил PMM-backed pool, публикацию и очистку двух PT после detach; synthetic requester `00:05.0` отсутствует, Bus Master выключен.
- `TEMP/stage771-vtd-dma-gsl-pmm-iqe`: отдельная сборка и Intel q35/TCG QEMU acceptance PASS. IQE-профиль сохранил fail-closed quarantine; предыдущая инвалидация/teardown-приёмка также PASS.

| Профиль | EFI, байт | SHA-256 EFI | Диск, байт |
|---|---:|---|---:|
| teardown | 2 157 056 | `8a44926ff865b24fa4d810a4bde36bbdb2b71c34f4a0744cf6ffbf991ebbaa64` | 17 825 792 |
| IQE | 2 157 056 | `222a4ad8fa85c7bdc4eb1f592a3961a60b9b77d383dfc294fc84b5a99e6020c6` | 17 825 792 |

## Границы результата

Пул передаётся заранее, helper управляет ограниченным числом PT и не является универсальным динамическим allocator для произвольных устройств/IOVA. Гостевой requester синтетический и отсутствует; реальная DMA-транзакция этим тестом не доказывается. Физическая NIC, ITE/timeout, multi-requester recovery, SMP и полная K8-регрессия остаются непроверенными. DEV-04 остаётся открытым.

## Снимок и артефакты

Предэтапный Office Git snapshot: `655834578b5ec428ec0b885057c1535812caff08` (`backup/stage-snapshots`). Сборки, QEMU-отчёты и снимки экрана лежат в двух каталогах `TEMP/stage771-vtd-dma-gsl-pmm-*`; активный демо-образ не пересобирался и не заменялся.

Подробная история файлов и Центра разработки: отчёт DEV-04 (материал в рабочем архиве).
