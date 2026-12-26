# Этап 846 — DEV-04: двухфазное завершение device leases

**Статус:** нативный lifecycle-сценарий принят; DEV-04 остаётся открытым.

## Результат

`p_end` теперь сразу отзывает принадлежащие компоненту leases: закрывает resolve/event-путь, маскирует IRQ и переводит запись в состояние revoke. Запись, поколение, ссылка компонента и квота ресурса сохраняются до прохода `p_reap`. `p_reap` завершает очистку и не продолжает освобождение компонента, если обнаруживает незавершённую активную запись владельца.

Так образуется реальная граница между немедленным запретом доступа и окончательным освобождением kernel-owned записи. Это основа для последующего DMA teardown, но сама по себе она ещё не ожидает QI receipt и не освобождает DMA page tables или PMM frames.

## Проверка и границы

`python -X utf8 -m unittest tests.kernel.test_platform.PlatformTests.test_common_objects_and_devices` — **PASS**, 1/1 за 19.047 с. Проверка компилирует GSL platform stack и прогоняет ownership/resource invariants для 1, 3, 7 и 32 компонентов, включая 1500 IPC-обменов. После `p_end` все четыре lease записи остаются отозванными, IRQ не доставляется; после `p_reap` записи очищены, счётчики ссылок и квот сходятся.

Это Native Windows/Clang harness, не гостевая QEMU-проверка. Этап не доказывает реальный DMA, работу VT-d/QI в production runtime, PMM release таблиц DMA, аппаратную совместимость или полную K8-регрессию. Графический демостенд не запускался. DEV-04 остаётся частичным.

Предэтапный Office snapshot: `3b56fe5ff487a41e7fe8ea6498be7bed3c1882c9`.

## Файлы

| Файл | Назначение | Строки; изменение относительно snapshot |
|---|---|---:|
| `src/kernel/core/platform_core.gsl` | отозванное состояние lease и разделённые begin/finalize действия | 1170; +40 |
| `src/kernel/core/platform_runtime.gsl` | барьер очистки device leases в `p_reap` | 5163; +2 |
| `tests/kernel/test_platform.py` | запрет доступа до reap и освобождение после reap | 2421; +6 |
| `docs/stages/KERNEL_STAGE_846.md` | отчёт этапа | 30 |
| `docs/reports/control-center/DEV-04-DMA-REAPER-LEASE-846.md` | история карточки DEV-04-660 | 8 |
| `CHANGELOG.md` | запись результата | 5380; +5 |
| `docs/roadmap/KERNEL_ROADMAP.md` | текущая точка | 252; без изменения числа строк |
| `docs/roadmap/KERNEL_CHECKLIST.md` | актуальный статус DEV-04 | 1017; без изменения числа строк |
