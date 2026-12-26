# Этап 603 — SAFE-05/K8: актуальный workers release ledger

**Дата:** 22 ноября 2026 года  
**Статус:** PASS в UP/QEMU профиле `workers`; общая регрессия и SAFE-05 остаются открыты.

## Цель

Проверить общий workers-сценарий на текущей двухпоточной модели и устранить ложный отказ восстановленного host-приёмщика Stage 299, который ожидал старое потребление памяти. Сохранить строгую проверку исполнения, cleanup и баланса; заменить только устаревшее число resource charge и дополнительно сверять фактический per-slot release ledger.

## Результат

- Свежая сборка `workers`, 3 компонента, QEMU 11.1/q35/TCG/UEFI, 128 МиБ, 1 CPU — PASS, `KERNEL: halt`.
- Все три компонента были созданы, выполнялись в общей планировочной нагрузке и завершились; QEMU подтвердил монотонное продвижение таймера CPL3.
- `released_pages=72`; ресурсные слоты 0–2 вернули по 24 страницы, остальные слоты пусты. Глобальный счётчик и сумма ledger совпали.
- `faults=0`; остаточные capabilities, requests, device leases, object references и component resources — 0.
- Замороженный Stage 299 ожидал 14 charged pages на worker. Текущая двухпоточная модель сообщает 23 charged pages и возвращает 24 страницы на компонент. Для workers-профиля обновлено только ожидание charge до 23; общий устаревший exact release equality заменён отдельной проверкой 24 страниц на каждый запущенный слот и нулевых хвостовых/живых записей.
- Целевые unit tests приёмщика: 4/4 PASS, в том числе позитивный ledger и отказ при неверном глобальном счётчике.

## Артефакты и резервирование

- Предэтапный Office Git backup: `f3841a49d8b03e6088886b4dc3169d553c44d6bc` (`603 — UP regression: актуальная проверка workers ledger`).
- Образ: `TEMP/k8-regression-20261122/workers-build-603/guseva-p0.img`.
- SHA-256 образа: `41f7bb7af88759437b7adda310b5a1255a185705d3a43bfe7144d7811ac13460`.
- QEMU отчёт: `TEMP/k8-regression-20261122/workers-build-603/boot-report.json`.
- Приёмочный отчёт: `TEMP/k8-regression-20261122/workers-build-603/platform-report.json`.

## Границы

Этот этап принимает только общий workers-профиль на одном CPU. Он не заменяет compiler suite, полный kernel suite, штатную сборку рабочего стола, полный K8 gate или остальные SAFE-05 критерии. SMP и конкурентное изменение PTE в KERNEL 1.0 не заявляются. Общая регрессия остаётся открытой из-за уже выявленных compiler/kernel ошибок; integration suite ранее прошёл 21/21.

## Изменённые файлы

| Файл | Назначение | Строки |
|---|---|---:|
| `tools/host/platform_check.py` | Workers-исключение из устаревших проверок Stage 299 и строгая проверка текущего ledger. | 4 517 |
| `tests/kernel/test_platform_check.py` | Позитивная проверка per-slot ledger и негативная проверка несходящегося счётчика. | 58 |
| `docs/stages/KERNEL_STAGE_603.md` | Протокол этапа. | 41 |
| `docs/reports/control-center/SAFE-05-UP-WORKERS-REGRESSION-603.md` | Краткий отчёт карточки SAFE-05. | 9 |
| `docs/roadmap/KERNEL_CHECKLIST.md` | Указатель текущего этапа и полный список отчётов. | 877 |
| `docs/roadmap/KERNEL_ROADMAP.md` | Следующий общий рубеж SAFE-05. | 1 |
| `CHANGELOG.md` | Хронология этапа. | 3 896 |
