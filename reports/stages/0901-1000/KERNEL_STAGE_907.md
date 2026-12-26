# Этап 907 — DEV-04: полная host K8-регрессия после этапа 906

**Дата:** 1 декабря 2026 года  
**Статус:** PASS для compiler/kernel/integration suites и целевого worker-ledger профиля. DEV-04 остаётся частичным до аппаратной приёмки.  
**Предэтапный Office Git snapshot:** `7739a18cc51d5d27d236c2c399a358f0a39cc2d8` (`907 — полная K8-регрессия после этапа 906`).

## Цель

Проверить host K8 suites после актуальной стандартной сборки и UP/QEMU-загрузки этапа 906. Отдельно проверить расхождение в release-ledger unit fixture, найденное первым полным прогоном.

## K8 suites

| Набор | Команда | Результат |
|---|---|---:|
| Compiler | `python -X utf8 -m unittest discover -s tests/compiler -p "test_*.py" -v` | PASS, 40/40, 33.167 с |
| Integration | `python -X utf8 -m unittest discover -s tests/integration -p "test_*.py" -v` | PASS, 26/26, 0.099 с |
| Kernel | `python -X utf8 -m unittest discover -s tests/kernel -p "test_*.py" -v` | PASS, 166/166, 517.826 с (повтор после исправления fixture) |

Первый kernel suite завершился 165/166: `test_workers_release_ledger_uses_current_two_thread_page_total` ожидал 24 страницы на worker, тогда как текущий host validator и принятый guest contract этапа 802 ожидают 25. Исправлена только тестовая fixture: теперь она моделирует `allocated=25`, `released=25`, итого 75 для трёх worker’ов. Целевой модуль `test_platform_check.py` прошёл 4/4.

## Гостевые проверки

- Свежая стандартная сборка/интерактивная UP/QEMU acceptance этапа 906: PASS, QEMU 11.1 q35/TCG, 128 МиБ, 1 CPU; образ SHA-256 `656419df71cdb0cab0e8db8871ca5973fd2ab14070360fbcd2845ecfd8e64715`. GUP1 exit 7301, supervisor/child live, IPC 0, Observer issues 0, mouse READY/event, первый кадр 1280×800.
- Целевой `workers`, count=3, в свежей сборке этапа 907: `test_boot.py` PASS; три компонента завершились, ledger подтвердил 75 освобождённых страниц (25/слот), faults=0. Образ SHA-256 `03a2f7037d30beb9ca2266edddd84115b789e321d5e2375d64e75fbea6b80bd8`.

## Границы

В host kernel suite повторный полный прогон чистый. Для стандартного рабочего стола после изменений 902/903 выполнен один QEMU smoke этапа 906, не три повтора; полный интерактивный K8 QEMU campaign не проводился. Этот этап не испытывал физические NIC/IOMMU, реальные аппаратные VT-d QI отказы или физический DMA teardown. DEV-04 остаётся открытым до отдельного тестового ПК; SMP вне UP-контракта.

## Артефакты

| Файл | Назначение | Строк / размер |
|---|---|---:|
| `docs/reports/control-center/DEV-04-K8-REGRESSION-907.md` | Краткая запись карточки | 5 строк |
| `tests/kernel/test_platform_check.py` | Исправленная worker-ledger fixture | 62 строки |
| `TEMP/stage907-k8-current/compiler-tests.log` | Compiler suite | 206 строк / 17 563 байта |
| `TEMP/stage907-k8-current/integration-tests.log` | Integration suite | 31 строка / 4 208 байт |
| `TEMP/stage907-k8-current/kernel-tests.log` | Первый прогон, stale fixture | 280 строк / 41 143 байта |
| `TEMP/stage907-k8-current/kernel-tests-rerun.log` | Повторный kernel suite PASS | 268 строк / 39 844 байта |
| `TEMP/stage907-worker-ledger/platform-report.json` | Гостевой worker ledger | 1 133 байта |
| `TEMP/stage907-worker-ledger/boot.log` | UART загрузки worker-профиля | 10 567 байт |
| `docs/stages/KERNEL_STAGE_906.md` | Предшествующая свежая desktop/QEMU smoke проверка | 41 строка |

