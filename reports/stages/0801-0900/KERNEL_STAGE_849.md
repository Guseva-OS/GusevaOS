# Этап 849 — DEV-04: отдельное состояние DMA teardown владельца

**Статус:** целевая native lifecycle-проверка PASS; DEV-04 остаётся частичным.

## Результат

Обычное завершение владельца больше не классифицируется как аппаратный DMA fault.

- Добавлен `status 5`: владелец завершён, DMA-домен ожидает kernel-supervisor teardown и подтверждённый QI.
- Переход `status 2 → 5` уменьшает число активных доменов, но не увеличивает счётчик аппаратного карантина. Повторная отметка уже `status 5` идемпотентна.
- При `p_end` пустая резервация по-прежнему безопасно снимается; активный домен получает отдельное состояние teardown-pending до отзыва device lease.
- `p_reap` оставляет компонент и DMA-запись на месте до будущего подтверждённого teardown. `p_end` принимает уже pending-запись при повторном проходе.

## Проверка и границы

`python -X utf8 -m unittest tests.kernel.test_platform.PlatformTests.test_common_objects_and_devices` — **PASS**, 1/1 за 19.513 с. Targeted native test собрал GSL platform module и проверил lifecycle 1/3/7/32 компонентов, 1500 IPC-обменов и owner teardown: status-1 reservation освобождена; synthetic status-2 запись переведена в status 5; active/quarantine counters согласованы; повторный переход в status 5 идемпотентен; `p_reap` удерживает владельца без QI receipt.

Тестовая status-2 запись синтетическая: фактическая VT-d активация, DMA-операции, production QI runtime, MMIO и аппаратная квитанция не выполнялись. Этап исправляет семантику состояния и интеграцию `p_end`/`p_reap`, но не выполняет QI teardown и не освобождает DMA page tables/PMM frames. QEMU и K8-регрессия не запускались. Графический демостенд не запускался: выполнялась внутренняя работа ядра.

Предэтапный Office Git snapshot: `29a52ce52d396c2efe9d95efe273edbcfaacaf98`.

## Файлы

| Файл | Назначение | Строки; изменение этапа |
|---|---|---:|
| `src/kernel/core/platform_dma.gsl` | отдельный `status 5`, переход owner exit и сохранение reaper gate | 2871; +22/−0 |
| `tests/kernel/test_platform.py` | переход owner teardown fixture и проверка идемпотентности | 2455; +2/−0 |
| `docs/stages/KERNEL_STAGE_849.md` | отчёт этапа | 35 |
| `docs/reports/control-center/DEV-04-DMA-OWNER-TEARDOWN-PENDING-849.md` | отчёт карточки Control Center | 7 |
| `CHANGELOG.md` | записи этапов 849, 848 и 847 | 5405; +15/−0 |
| `docs/roadmap/KERNEL_ROADMAP.md` | актуальная точка DEV-04 | 252; +1/−1 |
| `docs/roadmap/KERNEL_CHECKLIST.md` | принят этап 849, DEV-04 оставлен частичным | 1020; +1/−1 |
| `work/stage849-native-test.log` | вывод целевого теста; локальный рабочий журнал | 15 |

Изменённые исходники: `platform_dma.gsl` и owner fixture в `test_platform.py`. Созданы два Markdown-отчёта и локальный журнал проверки. В GUI или графические файлы этап не вносил изменения.
