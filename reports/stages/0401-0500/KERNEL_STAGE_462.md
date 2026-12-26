# Этап 462 — SAFE-04: отказ PMM при создании reverse-метаданных syscall 35

**Результат: PASS в целевом CPL3/QEMU-профиле. SAFE-04 остаётся открытым.**

## Что проверено

- Два CPL3 worker-компонента (ID 65538 и 65539) вызвали syscall 35 для VA `35299262464` при отсутствующей reverse-странице метаданных.
- До инъекции ядро создало недостающую map-страницу и переиспользовало уже существующую bitmap-страницу каждого владельца. На следующем выделении PMM однократно отказал при создании reverse-метаданных.
- При отказе syscall 35 вернул `IPC_EMPTY`; reverse-метаданные остались отсутствующими, PDE не был установлен. Счётчик страниц компонента вырос ровно на одну map-страницу, свободных кадров стало на один меньше, счётчик ошибок выделения вырос на один; счётчик отказов возврата не изменился, hook сброшен.
- Повтор syscall 35 создал reverse-метаданные, leaf page table и страницу данных (+3 страницы), вернул VA и предоставил CPL3 нулевую страницу. Компонент записал/прочитал сигнатуру `462462`; syscall 36 освободил кадр данных и пустую таблицу (−2 страницы). Сохранённые метаданные остаются учтёнными до завершения владельца.
- Host-checker проверил обе последовательности `17/35/17/35/17/36/17`, результаты, дельты PMM и квот, начальное и конечное отсутствие reverse-страницы/PDE, одноразовость отказа и успешный retry.

## Проверка

- Сборка: `python -X utf8 tools/host/build.py --platform-case scheduler-latency --out TEMP/stage462-safe04-reverse-meta-pmm-fail` — PASS, свежий fingerprint.
- QEMU: `python -X utf8 tools/host/qemu_acceptance.py --build TEMP/stage462-safe04-reverse-meta-pmm-fail --timeout 90` — PASS.
- Среда: QEMU 11.1.0, q35/TCG, 128 МиБ, 1 CPU; штатный `KERNEL: halt`.
- Общий профиль: 3 компонента, 16/16 IPC, 146 возвращённых страниц; faults=0, остаточные registry references=0, device leases=0. Component release ledger: `[16, 65, 65]`.
- SHA-256 образа: `b6991ff40bef6ee0b55da403ed8424298eb8d75953f8dfdccfeee4151af46392`.
- SHA-256 EFI: `32db1434900e51b511d9b83cc99499e4a89563256aa0ed4a7d107b79fce71f21`.

## Границы результата

Это адресная проверка syscall 35 в `scheduler-latency` на одном CPU. Она не закрывает SAFE-04 целиком и не подтверждает SMP, полную регрессию K8 или физическое оборудование. ABI не менялся. QEMU-лог содержит 1455 строк; машинный отчёт — `TEMP/stage462-safe04-reverse-meta-pmm-fail/platform-report.json`.

Предэтапный резерв Office Git: `130ed13380fb506379760279abce4382a68a8fae`.

## Файлы этапа

| Файл | Назначение | Изменения относительно старта этапа |
|---|---|---:|
| `src/kernel/core/platform_runtime.gsl` | Hook отказа PMM на reverse-метаданных и UART-снимок состояния | +119 / −0 строк |
| `src/drivers/platform_scheduler_latency.gsl` | CPL3 отказ/retry/release; существующий локальный драйвер дополнен сценарием этапа | +40 строк; файл — 487 строк |
| `tools/host/platform_check.py` | Проверка гостевой последовательности, PMM и остаточного состояния | +71 / −0 строк |
| `tools/host/qemu_acceptance.py` | Учёт двух новых инъекций в PMM-сводке | +2 / −1 строка |
| `docs/stages/KERNEL_STAGE_462.md` | Этот отчёт | создан, 42 строки |
| `docs/reports/control-center/SAFE-04-SYSCALL35-REVERSE-PMM-FAIL-462.md` | Краткая сводка для истории карточки | создан, 26 строк |
| `docs/roadmap/KERNEL_CHECKLIST.md` | Добавлена запись Stage 462; SAFE-04 остаётся открытым | +1 / −1 строка |
| `docs/roadmap/KERNEL_ROADMAP.md` | Обновлена текущая подтверждённая точка | +1 / −1 строка |
| `CHANGELOG.md` | Журнал этапа | +7 / −0 строк |

Артефакты свежей сборки и QEMU: `TEMP/stage462-safe04-reverse-meta-pmm-fail/` (`build-report.json`, `boot-report.json`, `platform-report.json`, `pmm-report.json`, `pmm-state.bin`, `boot.log`, EFI и диск-образ).
