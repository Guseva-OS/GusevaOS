# Этап 774 — DEV-04: динамическое отображение IOVA через PMM PT-пул

**Дата:** 28 ноября 2026 года  
**Статус:** целевая нативная проверка и свежая сборка пройдены; этап принят Codex по заявленному критерию. DEV-04 остаётся частичным.

## Цель и результат

Добавлено GSL-действие `dma_смежный_iova_из_pt_пула_отобразить`: ограниченный точный IOVA map до 64 страниц с отсутствующими leaf PT, выделяемыми из PMM-backed пула. Диапазон может пересечь одну границу PDE. До выделения выполняются проверки владельца и состояния DMA-домена, адресных диапазонов, существующих PDE/PTE, алиасов и достаточности свободных PT.

Добавлен отдельный отказной путь для RESERVED-домена: если отображение не прошло после выделения новой пустой PT, PDE и bitmap пула возвращаются в исходное состояние. Страницы PT остаются очищенными перед повторным использованием. Уже существующие таблицы не снимаются.

## Проверки

- `python -m unittest tests.kernel.test_platform.PlatformTests.test_pmm_dma_mapping_quarantine_unmap_and_return -v` — PASS, 1/1.
- Проверены: точное cross-PDE отображение, отказ при недостаточной ёмкости до публикации, отказ при несовпадающем root с откатом новых PDE/bitmap, запрет изменений после активации DMA-домена и последующий unmap/quarantine/cleanup.
- `python tools/host/build.py --out TEMP/stage774-pool-map` — `build_status=success`; обычная свежая сборка завершена.
- SHA-256 текущего `src/kernel/core/platform_dma.gsl` совпадает с fingerprint в `build-report.json`: `acb8e11951c59ebbc95a5471257db06ac07e9048e37f2128c2e3c2a82558f823`.
- EFI: 2 162 176 байт, SHA-256 `bdfff1d65dd6c8304a2d1b5365eb187e631e51327bee11eb454ab7963d89d8ef`. Образ: 17 825 792 байта, SHA-256 `601df4c01284371242757be85dec6adad07975335ee9582a74c99ed0da153d88`.

## Границы

Новый динамический map-путь отдельно в госте QEMU не запускался. Сборка подтверждает компиляцию текущего ядра, а Native lifecycle — поведение GSL-действия в targeted harness. Это не подтверждает работу произвольной физической NIC/DMA, multi-requester recovery, ITE/timeout, SMP или полной K8-регрессии. `TEMP/demo-active` не пересобирался и не заменялся. DEV-04 остаётся открытым.

## Исходники и артефакты

| Файл | Назначение | Строк после этапа |
|---|---|---:|
| `src/kernel/core/platform_dma.gsl` | PMM-backed dynamic IOVA mapping и безопасный rollback | 1 817 |
| `tests/kernel/test_platform.py` | отказной rollback сценарий и проверки lifecycle | 1 963 |
| `docs/stages/KERNEL_STAGE_774.md` | архивный отчёт этапа | 33 |
| `docs/reports/control-center/DEV-04-PMM-DYNAMIC-IOVA-774.md` | доказательства к карточке CRM | 23 |
| `TEMP/stage774-artifact-inventory.md` | перечень файлов сборки | 79 |

В `TEMP/stage774-pool-map` сохранены 69 файлов сборки; список и размеры — в инвентаре (материал в рабочем архиве). Предэтапный Office snapshot: `6ae908a81b2e47046906299cab0786962fcbe883`.
