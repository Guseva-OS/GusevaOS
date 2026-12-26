# Этап 461 — SAFE-04: отказ PMM при создании метаданных syscall 35

**Результат: PASS в целевом CPL3/QEMU-профиле.** SAFE-04 остаётся открытым.

## Что реализовано

- В целевом `scheduler-latency` профиле два CPL3-компонента обращаются к одной ленивой странице через syscall 35.
- Одноразовый отказ PMM происходит при выделении bitmap-метаданных после успешного создания map-страницы.
- После отказа остаётся только одна ожидаемая страница map; bitmap/reverse-страницы отсутствуют, PDE не установлен, квота компонента увеличена ровно на одну страницу, syscall возвращает `IPC_EMPTY`.
- Повторный syscall 35 успешно создаёт отображение с нулевым содержимым; владелец записывает сигнатуру `461461`, затем syscall 36 освобождает страницу и связанные страницы таблиц/метаданных согласно учёту.
- После диагностики этапа 459 его тестовый счётчик отказов возврата PMM очищается без зависимости от накопленного глобального счётчика отказов выделения. Это сохраняет нулевую резервную область PMM и не ослабляет общий host-checker.

## Проверка

- Сборка: `python.exe -X utf8 tools/host/build.py --platform-case scheduler-latency --out TEMP/stage461-safe04-metadata-pmm-fail` — PASS; fingerprint свежий.
- QEMU-приёмка: `python.exe -X utf8 tools/host/qemu_acceptance.py --build TEMP/stage461-safe04-metadata-pmm-fail --timeout 120` — PASS.
- Среда: QEMU 11.1.0, q35/TCG, 128 МиБ, 1 CPU; ядро достигло штатного `KERNEL: halt`.
- Проверены два CPL3-владельца (65538 и 65539), последовательности syscall 17/35/17/35/17/36/17, точные результаты, PTE/PDE, дельты квот и PMM, нулевой retry, сигнатура `461461` и финальное освобождение.
- Полный профиль создал 3 компонента, завершил 16/16 IPC-обменов, вернул 138 страниц; `faults=0`, остаточные registry references и device leases — 0.
- Снимок PMM принят: 1 базовая страница остаётся live, scratch-счётчик отказов возврата и все зарезервированные байты равны нулю.
- SHA-256 образа: `6990e5b850c42efdd9dc348bac95790971f94c4ba5f58de30fb956c66a00175d`.
- SHA-256 EFI: `1028b368baf74b9ae568f2847b845d9010ec25db3b7935fdd6d6ac744ea155da`.

## Границы результата

Подтверждён только адресный сценарий syscall 35 в QEMU на одном CPU и интегрированный профиль `scheduler-latency`. Это не закрывает SAFE-04 целиком и не подтверждает SMP, полную K8-регрессию или физическое оборудование. ABI не менялся.

Предэтапный резерв Office Git: `d72ea2f85af5cf07477bb09ea0436e27730d786b`.

## Файлы этапа

| Файл | Назначение | Изменения относительно резерва |
|---|---|---:|
| `src/kernel/core/platform_runtime.gsl` | Отказ/повтор syscall 35, диагностика и очистка тестового счётчика | +119 / −4 строки |
| `src/drivers/platform_scheduler_latency.gsl` | CPL3-сценарий SAFE-04-461 | новый, 448 строк |
| `tools/host/build_impl.py` | UTF-8 запуск GSL bootstrap-компилятора из pythonw-среды | +11 / −1 строка |
| `tools/host/platform_check.py` | Строгая проверка последовательности и учёта SAFE-04-461 | +82 / −0 строк |
| `tools/host/qemu_acceptance.py` | Учёт ожидаемых PMM fault injection в целевом профиле | +5 / −2 строки |
| `docs/stages/KERNEL_STAGE_461.md` | Этот отчёт | создан, 44 строки |
| `docs/reports/control-center/SAFE-04-SYSCALL35-METADATA-PMM-FAIL-461.md` | Сводка этапа в истории карточки | создан, 27 строк |
| `docs/roadmap/KERNEL_CHECKLIST.md`, `docs/roadmap/KERNEL_ROADMAP.md` | Отражение результата и актуальной точки | обновлены |
| `CHANGELOG.md` | Запись результата этапа | обновлён |

Артефакты сборки и проверки: `TEMP/stage461-safe04-metadata-pmm-fail/` (`build-report.json`, `boot-report.json`, `platform-report.json`, `pmm-report.json`, `pmm-state.bin`, `boot.log`).
