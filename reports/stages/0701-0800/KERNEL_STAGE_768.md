# Этап 768 — DEV-04: ограниченный first-fit выделитель IOVA

**Дата:** 28 ноября 2026 года  
**Статус этапа:** критерий ограниченного выделения и teardown проверен в Native и QEMU. DEV-04 остаётся частичным.

## Цель

Добавить ядру поиск свободного смежного диапазона IOVA для DMA-домена и связать его с уже проверенным отображением PMM-страниц и teardown. Успешное отображение само занимает найденные PTE; отдельный bitmap allocator не вводится.

## Реализация

Добавлено действие GSL `dma_смежный_iova_выделить_и_отобразить`. Оно ищет first-fit от указанной страницы только в одной таблице листьев, поддерживает запросы 1–64 страницы и сразу передаёт найденный диапазон существующему атомарному map-действию. Занятые PTE служат источником истины; без свободного смежного интервала действие возвращает `0` без изменения таблиц. Область ограничена одной таблицей на 512 записей (2 МиБ), а не всем IOVA-пространством.

Гостевой PMM/EDU сценарий теперь выделяет writable target через этот allocator после уже занятой read-only source-страницы. В проверяемом профиле first-fit выбрал `0x07001000`; штатный teardown снял это отображение до QI/WAIT, затем detached контекст и вернул PMM-кадр. Отказной профиль с IQE подтвердил, что после снятия PTE кадр остаётся зарезервированным, а домен — в карантине.

## Проверки

- `python -m py_compile tests/kernel/test_platform.py` — PASS.
- `python tests/kernel/test_platform.py PlatformTests.test_pmm_dma_mapping_quarantine_unmap_and_return` — PASS 1/1. Нативный сценарий выделил шесть смежных PMM-кадров и три неперекрывающихся IOVA-диапазона по две страницы; проверил first-fit, неизменность PTE при отказе на границе таблицы, quarantine, атомарное снятие всех диапазонов и обнуление страниц при повторной выдаче.
- Свежая сборка `TEMP/stage768-vtd-dma-first-fit`: `build_status=success`, режим `vtd-dma-gsl-pmm-teardown`; QEMU Intel q35/TCG — **PASS**. Гостевой журнал содержит `DMA: GSL IOVA first-fit selected 0x07001000 after the occupied source page`; QMP/trace подтвердили передачу DMA payload и teardown с QI/WAIT.
- Свежая сборка `TEMP/stage768-vtd-dma-first-fit-iqe`: `build_status=success`, режим `vtd-dma-gsl-pmm-iqe`; QEMU Intel q35/TCG — **PASS**. Гость подтвердил тот же выделенный IOVA; при IQE PMM-кадр сохранён, домен остался quarantined.

| Образ | Размер | SHA-256 |
|---|---:|---|
| `TEMP/stage768-vtd-dma-first-fit/guseva-p0.img` | 17 825 792 байта | `5bd54164996188ddc30fd5e73a2364773bda992c60a99fd098fca0dc65d4766c` |
| `TEMP/stage768-vtd-dma-first-fit-iqe/guseva-p0.img` | 17 825 792 байта | `368f835056175119fdf9c30801b80897caa76f9ddb1d7281de3631b66cae28ed` |

## Границы результата

Это ограниченный allocator для одной leaf-таблицы, а не глобальное управление всем IOVA-пространством и не production NIC DMA API. Проверка использует QEMU EDU/VT-d на одном CPU; физическое сетевое устройство и полная K8-регрессия не проверялись. DEV-04/UI-09 остаются открытыми.

## Снимок и файлы

Предэтапный Office Git snapshot: `f01d70118c1cdccafa9b832cd1a457f165089d99`, ветка `backup/stage-snapshots`.

Созданные файлы: этот отчёт этапа; отчёт Control Center `docs/reports/control-center/DEV-04-IOVA-FIRST-FIT-768.md`. Изменённые исходники, документация и число добавленных/удалённых строк перечислены в отчёте Control Center. Проверочные сборки и QEMU-отчёты сохранены в указанной папке `TEMP`.
