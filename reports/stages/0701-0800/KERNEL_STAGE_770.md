# Этап 770 — DEV-04: first-fit IOVA через две соседние PT

**Дата:** 28 ноября 2026 года
**Статус:** критерий ограниченного first-fit проверен в Native и двух Intel QEMU-профилях; DEV-04 остаётся частичным.

## Цель и результат

Расширен bounded first-fit allocator DMA IOVA для двух заранее подготовленных соседних PT. Поиск рассматривает свободные окна до 64 страниц: внутри первой таблицы, через единственную границу PT и внутри второй таблицы. Каждая попытка передаётся существующему атомарному map-действию; отказ из-за занятой PTE не публикует частичную запись. Поиск не переходит границу root и не создаёт таблицы страниц самостоятельно.

Гостевой сценарий занимает IOVA `0x071fe000`, затем просит first-fit окно на две страницы начиная с этой позиции. Allocator пропускает занятый кандидат и отображает `0x071ff000–0x07200000` в `PT[511]` и `PT2[0]`. После остановки requester и карантина очищаются blocker и обе новые записи до QI/WAIT; контекст снимается только после подтверждённого WAIT.

## Проверки

- `python -m py_compile src/kernel/arch/x86_64/platform_codegen.py tools/host/qemu_acceptance.py tests/kernel/test_platform.py` — PASS.
- `python -m unittest tests.kernel.test_platform.PlatformTests.test_pmm_dma_mapping_quarantine_unmap_and_return` — PASS, 1/1. Native проверил пропуск занятого первого окна, cross-PT first-fit, продолжение поиска во второй PT при занятой границе, сохранность blocker, отказ дубликата без мутации, запрет активного unmap, quarantine, очистку всех PTE, invalidation gate и zero-on-reuse PMM кадров.
- Свежая сборка `TEMP/stage770-vtd-dma-two-pt-first-fit` — PASS; Intel q35/TCG QEMU acceptance — PASS. Машинный отчёт: `allocator_first_fit=PASS`, выбран `0x071ff000`, blocker `0x071fe000` сохранён при map, `PT[510]`, `PT[511]` и `PT2[0]` очищены после teardown.
- Свежая сборка `TEMP/stage770-vtd-dma-two-pt-first-fit-iqe` — PASS; Intel q35/TCG QEMU acceptance — PASS. Тот же first-fit и cleanup; при IQE PMM кадр и domain/context остались удержаны в quarantine.

| Профиль | EFI, байт | SHA-256 EFI | Диск, байт | SHA-256 диска |
|---|---:|---|---:|---|
| `TEMP/stage770-vtd-dma-two-pt-first-fit` | 2 142 720 | `bb8c3a1ebb388b02bd09a14c333a146682a5a548f54a1721f17129330bda312f` | 17 825 792 | `a8578245e85a0866ba27f7b0160a821129d4a274ac27a42055dfecce9fbea241` |
| `TEMP/stage770-vtd-dma-two-pt-first-fit-iqe` | 2 142 720 | `483ae91b7aed9c3007ba2eaf5932ab749cb58e806585748e1dafe9a71221b421` | 17 825 792 | `16a6abbcccdd57d47be70799d464d96d7f50d4f0ece8c89f394b0a73392cd5f7` |

## Границы результата

Это first-fit allocator только для пары заранее подготовленных соседних PT и диапазонов до 64 страниц. Он не выделяет/освобождает PT, не обслуживает произвольное IOVA-пространство или произвольные requester и не доказывает production DMA для NIC. Физическая NIC, ITE/timeout, multi-requester recovery, SMP и полная K8-регрессия не проверялись. DEV-04 остаётся открытым.

## Снимок и изменённые файлы

Предэтапный Office Git snapshot: `adbba54ed494a15056d3f5203c7ca0c6c26872f2` (`backup/stage-snapshots`). Подробный список изменённых файлов, число строк и артефактов находится в отчёте Control Center (материал в рабочем архиве). Сборки и QEMU-отчёты сохранены в двух каталогах `TEMP/stage770-vtd-dma-two-pt-first-fit*`; `TEMP/demo-active` не изменялся.