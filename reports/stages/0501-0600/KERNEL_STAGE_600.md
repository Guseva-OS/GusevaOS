# Этап 600 — SAFE-05: rollback syscall 45 при отказе квоты

**Дата:** 22 ноября 2026 года  
**Статус:** PASS в CPL3/QEMU профиле `surface`; SAFE-05 остаётся открытым.

## Цель и результат

Проверить отказ syscall 45 при исчерпании квоты страниц после появления раздельных дескрипторов смежных резервов: отказ не должен оставлять списание или скрытую запись, а исходную политику квоты можно восстановить.

CPL3 снял текущий снимок ресурсов и временно установил лимит страниц в `usage + 1` (в этом прогоне — 33). Первый одно-страничный reserve прошёл, следующий смежный reserve вернул `IPC_LIMIT`. После снятия первого диапазона повторное резервирование адреса отказавшего вызова прошло, что подтвердило отсутствие утечки квоты и остаточного дескриптора. Диапазон освобождён, stale-повтор отвергнут, исходные usage и limit восстановлены.

## Приёмка

- Предэтапная резервная копия отправлена в Office Git до изменения исходников: `85177643b69f3c4a057d2e5a1fdf730eccebc41e` (`600 — SAFE-05: rollback syscall 45 при отказе квоты соседнего резерва`).
- Сборка: `py -X utf8 tools/host/build.py --out TEMP/stage600-safe05-adjacent-quota --platform-case surface` — PASS.
- QEMU: `py -X utf8 tests/kernel/test_boot.py --build TEMP/stage600-safe05-adjacent-quota --timeout 180` — PASS, QEMU 11.1/q35/TCG/UEFI/128 МиБ/1 CPU.
- `processes.safe05_adjacent_reserve_quota_rollback.result = PASS`: first reserve success, second adjacent reserve `IPC_LIMIT`, same-address retry success after release, quota usage/limit restored.
- Сквозные счётчики профиля: `components=1`, `spawned=1`, `faults=0`, `reported_reaped_pages=55`, `component_release_ledger_pages=55`, `remaining_component_resources=0`.
- SHA-256 образа: `28aa7f4378721ee9f4436a69e71c6ce37642c0fae6d5c785c63b463b392cf70a`.

## Границы

Проверена одна квотная граница `usage + 1`, два смежных одно-страничных вызова и cleanup в одном CPL3-компоненте на одном CPU. Максимальная квота дескрипторов, SMP, PTE-race и полная K8-регрессия здесь не проверялись. SAFE-05 остаётся открытым.

## Файлы этапа

| Файл | Назначение | Строки / изменение |
|---|---|---:|
| `src/drivers/platform_surface.gsl` | Гостевой сценарий квотного отказа и восстановления | 1 109 строк; +45 / −0 |
| `tools/host/platform_check.py` | Host oracle Stage 600 | 4 366 строк; +25 / −0 |
| `docs/roadmap/KERNEL_CHECKLIST.md` | Текущая точка, число отчётов и индекс этапов | 817 строк; +3 / −2 |
| `docs/roadmap/KERNEL_ROADMAP.md` | Краткая актуальная сводка | 1 строка; +1 / −1 |
| `CHANGELOG.md` | История Stage 600 | 2 664 строки; +7 / −0 |
| `docs/stages/KERNEL_STAGE_600.md` | Полный протокол приёмки | 29 строк; создан |
| `docs/reports/control-center/SAFE-05-ADJACENT-QUOTA-600.md` | Сводка активной карточки SAFE-05 | 3 строки; создан |
| `TEMP/stage600-safe05-adjacent-quota/` | Сборка и QEMU-артефакты | 75 файлов; 35 898 243 байта |
| `TEMP/stage600-build.log`, `TEMP/stage600-qemu.log` | Логи сборки и приёмки | 202 и 1 215 строк |
| `TEMP/stage600-source-snapshot/` | Снимок исходников и отчётности | 7 файлов |
| `TEMP/stage600-artifact-manifest.tsv` | Пути, размеры и SHA-256 артефактов | 85 строк; 84/84 хеша проверены |

