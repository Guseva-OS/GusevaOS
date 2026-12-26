# Этап 599 — SAFE-05: атомарный отказ syscall 46 при отображённой странице

**Дата:** 22 ноября 2026 года  
**Статус:** PASS в CPL3/QEMU профиле `surface`; SAFE-05 остаётся открытым.

## Цель и результат

Проверить, что syscall 46 не удаляет запись резерва, если хотя бы одна страница диапазона отображена, и что отказ не мешает последующему использованию остальной части диапазона.

CPL3 создал резерв на три страницы, отобразил среднюю страницу и вызвал unreserve. Ядро вернуло `IPC_DENIED`. Повторный reserve того же диапазона вернул `IPC_STALE`, а отображение третьей страницы успешно прошло, подтверждая сохранность резерва после отказа. После снятия обеих PTE весь диапазон освободился; повторный unreserve вернул `IPC_STALE`.

## Приёмка

- Предэтапная резервная копия отправлена в Office Git до изменения исходников: `12012ee51ed2a042f670bd334bd62a4ca81f26fb` (`599 — SAFE-05: атомарный отказ syscall 46 при отображённой странице`).
- Сборка: `py -X utf8 tools/host/build.py --out TEMP/stage599-safe05-mapped-unreserve --platform-case surface` — PASS.
- QEMU: `py -X utf8 tests/kernel/test_boot.py --build TEMP/stage599-safe05-mapped-unreserve --timeout 180` — PASS, QEMU 11.1/q35/TCG/UEFI/128 МиБ/1 CPU.
- `processes.safe05_mapped_unreserve_atomic_denial.result = PASS`: `IPC_DENIED`, reservation preserved, third page mapped after denial, two PTE removed, range released and stale retry rejected.
- Сквозные счётчики профиля: `components=1`, `spawned=1`, `faults=0`, `reported_reaped_pages=53`, `component_release_ledger_pages=53`, `remaining_component_resources=0`.
- SHA-256 образа: `d257cbf9d49848d6e2e154165865d2d308fb2361b2de5eb067965007e85294ac`.

## Границы

Проверен один трёхстраничный диапазон с отображением средней, затем третьей страницы, в одном CPL3-компоненте на одном CPU. Это не проверяет SMP, конкурентный PTE revoke, исчерпание квоты дескрипторов или полную K8-регрессию. SAFE-05 остаётся открытым.

## Файлы этапа

| Файл | Назначение | Строки / изменение |
|---|---|---:|
| `src/drivers/platform_surface.gsl` | CPL3-сценарий отказа syscall 46 и cleanup | 1 064 строки; +28 / −0 |
| `tools/host/platform_check.py` | Host oracle Stage 599 | 4 341 строка; +19 / −0 |
| `docs/roadmap/KERNEL_CHECKLIST.md` | Текущая точка и индекс этапов | 816 строк; +2 / −1 |
| `docs/roadmap/KERNEL_ROADMAP.md` | Краткая актуальная сводка | 1 строка; +1 / −1 |
| `CHANGELOG.md` | История Stage 599 | 2 659 строк; +7 / −0 |
| `docs/stages/KERNEL_STAGE_599.md` | Полный протокол приёмки | 29 строк; создан |
| `docs/reports/control-center/SAFE-05-MAPPED-UNRESERVE-599.md` | Сводка активной карточки SAFE-05 | 3 строки; создан |
| `TEMP/stage599-safe05-mapped-unreserve/` | Сборка и QEMU-артефакты | 75 файлов; 35 889 820 байт |
| `TEMP/stage599-build.log`, `TEMP/stage599-qemu.log` | Логи сборки и приёмки | 202 и 1 203 строки |
| `TEMP/stage599-source-snapshot/` | Снимок исходников и отчётности | 7 файлов |
| `TEMP/stage599-artifact-manifest.tsv` | Пути, размеры и SHA-256 артефактов | 85 строк; 84/84 хеша проверены |

