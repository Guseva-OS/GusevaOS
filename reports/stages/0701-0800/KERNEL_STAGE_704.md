# Этап 704 — UI-09: привязка UDP endpoint к очереди ядра

**Статус:** kernel route table реализована; 19/19 native-сценариев PASS; EFI build PASS. UI-09 остаётся открытым.

## Реализация

В `src/kernel/core/platform_network.gsl` добавлена таблица маршрутов, связывающая полный generation handle endpoint, его владельца и kernel-owned UDP inbox (адрес и размер). Привязка разрешается только внутреннему вызову ядра, сверяет актуальность endpoint в listener registry, владельца, порт и поля queue descriptor. Проверяются диапазоны таблиц и их непересечение. Повторная привязка того же endpoint или очереди отклоняется; предусмотрена очистка всех маршрутов владельца до освобождения его очередей.

Таблица не принимает указатель очереди от CPL3. Её вызывает только kernel path после разрешённого выделения очереди. Перед teardown компонента вызывающая lifecycle логика должна сначала очистить route table, затем закрыть listeners и освободить очереди. Сейчас это primitive, не подключённый к общему lifecycle syscall пути.

## Проверка

- `python -m unittest tests.kernel.test_network_parser -v` — **19/19 PASS**; добавлены проверки привязки endpoint→queue, владельца, полномочия, дубликата, alias и очистки владельца.
- `python tools/host/build.py --out TEMP/stage704-net-route-binding` — **EFI build PASS**, 9 компонентов; EFI SHA-256 `62fbff396a43800bccef8d8cc624e6a04f45b0db48903514a9092f15d59f93ae`; image SHA-256 `a8b836af5cc423abe2316af8db16c57eeaf2f56f54dc936d0eb589bf3fb85278`.
- QEMU/guest, NIC TX/RX, DMA, IRQ и LAN не запускались. USB/флешка не изменялись.

## Что ещё не готово

Нет route-based автоматического RX dispatch, CPL3 network syscall/IPC интерфейса и политики полномочий, runtime NIC driver, BAR/IRQ lease и production DMA/IOVA. Поэтому рабочий сетевой сервер, доступный приложениям или физической сети, пока не заявляется. Следующий kernel шаг — использовать route table в RX/TX path и добавить защищённый syscall-facing send/receive слой, сохраняя границу до драйвера за production DMA контрактом.

## Файлы

- `src/kernel/core/platform_network.gsl` — 923 строки, изменён: parser, listeners, inbox, TX builder и endpoint queue binding.
- `tests/kernel/test_network_parser.py` — 458 строк, изменён: native harness, 19 сценариев.
- `docs/roadmap/KERNEL_CHECKLIST.md` — 909 строк, изменён: UI-09 частично реализован.
- `docs/roadmap/KERNEL_ROADMAP.md` — 132 строки, изменён: актуальная сводка.
- `CHANGELOG.md` — 4480 строк, изменён: запись этапа 704.
- `docs/stages/KERNEL_STAGE_704.md` — отчёт этапа, 32 строки.
- `docs/reports/control-center/UI-09-NETWORK-QUEUE-BINDING-704.md` — CRM-отчёт, 9 строк.
- `work/control-center/UI-09-NETWORK-stage.json` — CRM-событие, 6 строк.

Предэтапный Office Git snapshot: `c5deb8ac2bb50771af2dd5c06b6692be4f852dc9`.
