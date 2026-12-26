# Этап 597 — SAFE-05: syscall 68 проверяет третий чанк GUP1-пакета

**Дата:** 22 ноября 2026 года  
**Статус:** PASS в CPL3/QEMU профиле `surface`; SAFE-05 остаётся открытым.

## Цель и результат

Проверить цикл syscall 68 на буфере длиннее двух полных чанков проверки. CPL3 передал некорректный GUP1-пакет длиной 8193 байта. Две первые страницы отображены, третья PTE снята: syscall вернул `IPC_BAD_POINTER`, контрольное значение первого чанка сохранилось. После remap syscall повторно просканировал три участка размером 4096+4096+1 и дошёл до форматного валидатора (`IPC_BAD_MESSAGE`). Потомок не создан.

Тест самостоятельно снял три отображения и резерв. Host oracle подтвердил `components=1`, `spawned=1`, `faults=0`, возврат 45 страниц с совпадающим ledger и отсутствие остаточных ресурсов.

## Наблюдение по резервам

Первый прогон использовал автоматический адрес. Резерв оказался смежным с ранее созданным диапазоном; проверка освобождения добавленного хвоста завершилась маркером `59714`. По коду `p_memory_reserve` объединяет смежные записи, расширяя существующий узел, а `p_memory_unreserve` ищет узел только по точному `node_start`. Поэтому адрес возвращённого расширения не совпадает с началом объединённой записи и не освобождается syscall 46. Для целевого теста выбран отдельный свободный адресный hint `34376515584`, после чего reserve/map/unmap/unreserve прошли.

Это оставленное открытым поведение пары syscall 45/46: нужен отдельный этап с критерием сохранения и освобождения смежных диапазонов. Stage 597 не менял ядро ради обхода этого поведения и не считает его исправленным.

## Приёмка

- Сборка: `py -X utf8 tools/host/build.py --out TEMP/stage597-safe05-syscall68-three-chunks --platform-case surface` — PASS.
- QEMU: `py -X utf8 tests/kernel/test_boot.py --build TEMP/stage597-safe05-syscall68-three-chunks --timeout 180` — PASS, QEMU 11.1/q35/TCG/UEFI/128 МиБ/1 CPU.
- `platform-report.json` содержит `safe05_syscall68_three_chunk_package_pte_hole.result = PASS`: отсутствующая третья PTE дала `IPC_BAD_POINTER`; после remap malformed-пакет вернул `IPC_BAD_MESSAGE`; все три PTE сняты, резерв снят.
- Образ SHA-256: `407b937b60bc1d780353f47a94882ab2463c80a2bd0f6398417155a6546f1d95`.
- Итоговые счётчики: `components=1`, `spawned=1`, `faults=0`, `reported_reaped_pages=45`, `component_release_ledger_pages=45`, `remaining_component_resources=0`.

## Границы

Проверен один CPL3/QEMU профиль на одном CPU, длина 8193 и PTE-hole последнего байта третьего чанка. Этап не подтверждает максимальный размер GUP1, SMP, конкурентное изменение PTE или полную K8-регрессию. Syscall 45/46 adjacent-range ограничение выявлено, но не исправлено. SAFE-05 остаётся открытым.

Предэтапный Office backup: `92c2e4b5dddb715dabe8c26006b967429fb13bed` (`597 — SAFE-05 syscall 68: три чанка буфера пакета`).

## Файлы этапа

| Файл | Назначение | Строки / изменение |
|---|---|---:|
| `src/drivers/platform_surface.gsl` | CPL3-сценарий из трёх чанков, remap и очистки | 1 017 строк; +47 / −0 |
| `tools/host/platform_check.py` | Host oracle Stage 597 | 4 323 строки; +25 / −0 |
| `tests/kernel/test_boot.py` | QEMU runner; использован без изменений | 817 строк |
| `docs/roadmap/KERNEL_CHECKLIST.md` | Текущая точка, отчёт и индекс | 871 строка; +3 / −2 |
| `docs/roadmap/KERNEL_ROADMAP.md` | Текущая сводка | 1 строка; +1 / −1 |
| `CHANGELOG.md` | История Stage 597 | 3 851 строка; +6 / −0 |
| `docs/stages/KERNEL_STAGE_597.md` | Полный протокол этапа | 49 строк; создан |
| `docs/reports/control-center/SAFE-05-SYSCALL68-THREE-CHUNKS-597.md` | Краткая сводка карточки | 9 строк; создан |
| `TEMP/stage597-safe05-syscall68-three-chunks/` | Сборка и успешный QEMU-прогон | 75 файлов; 35 878 025 байт |
| `TEMP/stage597-build.log`, `TEMP/stage597-qemu.log` | Журналы успешных сборки и QEMU | 202 и 1 161 строка |
| `TEMP/stage597-initial-failure-boot.log` | Диагностика первого прогона с соседним reserve | 231 строка |
| `TEMP/stage597-source-snapshot/` | Снимок исходников и отчётности | 8 файлов; включены в manifest |
| `TEMP/stage597-artifact-manifest.tsv` | Пути, размеры и SHA-256 артефактов | 87 строк; 86/86 хешей проверены |

