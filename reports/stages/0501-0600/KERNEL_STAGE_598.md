# Этап 598 — SAFE-05: независимое снятие смежных резервов syscall 45/46

**Дата:** 22 ноября 2026 года  
**Статус:** PASS в CPL3/QEMU профиле `surface`; SAFE-05 остаётся открытым.

## Цель и результат

Исправить дефект, обнаруженный первым прогоном этапа 597: syscall 45 объединял смежные резервирования в один узел, но syscall 46 искал узел только по точному исходному адресу. Поэтому добавленный к резерву хвост нельзя было снять отдельно.

Ядро теперь сохраняет каждый успешный вызов reserve отдельной записью. CPL3/QEMU создал по соседству резерв на две страницы и резерв на три страницы. Второй диапазон снят отдельно; попытка повторно занять первый вернула `IPC_STALE`, подтверждая, что он сохранился. Затем первый диапазон успешно снят, а повторный unreserve второго вернул `IPC_STALE`.

## Приёмка

- Предэтапная резервная копия отправлена в Office Git до изменения исходников: `1964b3945b151567803ea016778f7176e1dd0c56` (`598 — SAFE-05: смежные syscall 45/46 reserve-unreserve`).
- Сборка: `py -X utf8 tools/host/build.py --out TEMP/stage598-safe05-adjacent-reserve --platform-case surface` — PASS.
- QEMU: `py -X utf8 tests/kernel/test_boot.py --build TEMP/stage598-safe05-adjacent-reserve --timeout 180` — PASS, QEMU 11.1/q35/TCG/UEFI/128 МиБ/1 CPU.
- `processes.safe05_adjacent_reserve_lifecycle.result = PASS`: диапазоны `[35433345024, +2 страницы]` и `[35433353216, +3 страницы]` смежны; оба освобождены раздельно; повторные операции дали ожидаемый `IPC_STALE`.
- Сквозные счётчики профиля: `components=1`, `spawned=1`, `faults=0`, `reported_reaped_pages=47`, `component_release_ledger_pages=47`, `remaining_component_resources=0`.
- SHA-256 образа: `330348d0fb373898e135e0d66d1dd328b219980e5229d38507cc6d6fd12c02c8`.

## Границы

Проверено точное соседство двух резервов размером 2 и 3 страницы в одном CPL3-компоненте на одном CPU. Проверка не покрывает заполнение максимальной квоты дескрипторов, SMP, конкурентное изменение PTE и полную K8-регрессию. SAFE-05 остаётся открытым.

## Файлы этапа

| Файл | Назначение | Строки / изменение |
|---|---|---:|
| `src/kernel/core/platform_runtime.gsl` | Раздельные записи резервов в syscall 45 | 4 344 строки; +4 / −12 |
| `src/drivers/platform_surface.gsl` | CPL3-сценарий adjacent reserve/unreserve | 1 036 строк; +19 / −0 |
| `tools/host/platform_check.py` | Host oracle и запись результата Stage 598 | 4 322 строки; +16 / −0 |
| `docs/roadmap/KERNEL_CHECKLIST.md` | Текущая точка и индекс этапов | 815 строк; +2 / −1 |
| `docs/roadmap/KERNEL_ROADMAP.md` | Краткая актуальная сводка | 1 строка; +1 / −1 |
| `CHANGELOG.md` | История Stage 598 | 2 654 строки; +7 / −0 |
| `docs/stages/KERNEL_STAGE_598.md` | Полный протокол приёмки | 30 строк; создан |
| `docs/reports/control-center/SAFE-05-ADJACENT-RESERVE-598.md` | Сводка активной карточки SAFE-05 | 3 строки; создан |
| `TEMP/stage598-safe05-adjacent-reserve/` | Сборка и QEMU-артефакты | 75 файлов; 35 880 396 байт |
| `TEMP/stage598-build.log`, `TEMP/stage598-qemu.log` | Логи сборки и приёмки | 202 и 1 173 строки |
| `TEMP/stage598-source-snapshot/` | Снимок исходников и отчётности | 8 файлов |
| `TEMP/stage598-artifact-manifest.tsv` | Пути, размеры и SHA-256 артефактов | 86 строк; 85/85 хешей проверены |

