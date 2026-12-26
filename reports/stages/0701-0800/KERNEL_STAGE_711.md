# Этап 711 — UI-09: единый runtime-контур UDP и очистка `p_reap`

**Статус:** завершён в заявленном объёме. UI-09 остаётся в работе.

## Результат

Ядро теперь хранит UDP listeners, маршруты и TX registry в одной kernel-owned странице размером 4 КиБ. В странице зарезервированы bounded-таблицы до 32 слушателей, 32 маршрутов и 32 TX-очередей. При старте платформа выделяет и инициализирует страницу; если это не удаётся, сетевые таблицы остаются выключенными, а обычная загрузка продолжается.

`p_reap` выполняет единый preflight до изменения любого сетевого состояния: проверяет размер и расположение runtime-страницы, listeners, routes, quiesce-флаг и все TX-очереди завершаемого generation. При ошибке ни одна из трёх таблиц не очищается, а завершение компонента откладывается. После успешной проверки закрываются и удаляются TX-очереди, затем удаляются маршруты и listeners владельца, после чего продолжается штатное освобождение компонента.

Это серверная основа kernel UDP: регистрация endpoint’ов, направление принятых пакетов к очередям, подготовка ответных кадров и согласованный жизненный цикл. Однако сетевой драйвер ещё не передаёт кадры в эти таблицы: физического NIC consumer нет, а сетевые действия ещё не опубликованы приложению через CPL3 API/IPC. Поэтому обмена с тестовым компьютером этот этап не обеспечивает.

## Проверка

- `python -m unittest tests.kernel.test_network_parser -v` — **29/29 PASS**. Сквозная native-проверка подтверждает deferred cleanup при `quiesce=0`, отказ без частичной очистки при повреждённой TX-очереди и удаление listener/route/TX-очереди после исправления состояния.
- `python tools/host/build.py --out TEMP/stage711-network-endpoint-lifecycle` — **EFI build PASS**, 9 компонентов; EFI **2 021 888 байт**, SHA-256 `881a8909dc20f3854fb03244c83d00421554071c8ee32547c94103ac8e526426`; образ SHA-256 `89a7e18fee68173aab0b8ed24621066c491a74b9289ca7dabfe75840531d19fb`.
- Не запускались QEMU/guest, NIC, DMA/IRQ, LAN и тестовый компьютер. USB/флешка не изменялась.

## Границы результата

Подтверждены kernel-owned runtime registries и их согласованная очистка при завершении компонента. Не подтверждены реальный RX/TX через сетевое устройство, PCI BAR/IRQ lease, подключение к DEV-04 production DMA/IOVA, CPL3 syscall/IPC и удалённый диагностический мост. Следующий серверный шаг — довести kernel UDP endpoint до безопасного прикладного интерфейса и соединить его с драйверным RX/TX путём, соблюдая DEV-04 допуск. Физическую приёмку оставляем для отдельного тестового ПК.

## Изменённые файлы

- `src/kernel/core/platform_network.gsl` — endpoint/route/TX registries и проверки очистки, 1 554 строки.
- `src/kernel/core/platform_acceptance.gsl` — инициализация общей runtime-страницы, 1 872 строки.
- `src/kernel/core/platform_runtime.gsl` — атомарный preflight и очистка таблиц в `p_reap`, 4 529 строк.
- `tests/kernel/test_network_parser.py` — lifecycle и отказные сценарии, 864 строки.
- `docs/roadmap/KERNEL_CHECKLIST.md` — статус UI-09, 909 строк.
- `docs/roadmap/KERNEL_ROADMAP.md` — текущий результат, 146 строк.
- `CHANGELOG.md` — запись этапа, 4 525 строк.
- `docs/stages/KERNEL_STAGE_711.md` — этот отчёт, 37 строк.
- `docs/reports/control-center/UI-09-NETWORK-UDP-RUNTIME-711.md` — карточка этапа, 11 строк.
- `work/control-center/UI-09-NETWORK-stage.json` — событие истории Control Center, 6 строк.
- `work/control-center/UI-09-NETWORK-task.json` — актуальная запись карточки UI-09.

Предэтапный Office Git snapshot: `564685e1818d3d5c81112f4d336d80d7999f2ff3`.
