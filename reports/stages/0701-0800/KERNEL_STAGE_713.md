# Этап 713 — UI-09: единый UDP ingress dispatcher

**Статус:** завершён в заявленном объёме; UI-09 остаётся в работе.

## Результат

Добавлен единый kernel ingress action `сеть_udp_пакет_обработать` поверх общей 4-КиБ runtime-страницы. До чтения таблиц проверяются размер и выравнивание runtime, подписи listeners/routes/TX registry, границы и взаимные пересечения входного кадра, parser scratch, выходного кадра, runtime и всех зарегистрированных TX очередей.

После проверки Ethernet/IPv4/UDP кадр разбирается один раз. UDP/7400 зарезервирован для точного диагностического `GUSEVA-PING/1`; ядро формирует равный по размеру `GUSEVA-PONG/1` в owner/generation-bound TX FIFO. Другие UDP-порты идут через зарегистрированный route в inbox CPL3 endpoint’а. Та же строка `GUSEVA-PING/1` на порту приложения остаётся обычными данными. Некорректный probe на зарезервированном порту отвергается. Никакие удалённые команды или системные сведения не публикуются.

Это соединяет parser, UDP endpoint registry, routed RX, diagnostic responder и bounded TX на уровне общей входной точки ядра. Это ещё не аппаратный NIC путь: драйвер RX/TX, PCI BAR/IRQ lease, production DMA/IOVA, CPL3 syscall/IPC и удалённый мост не подключены.

## Проверка

- `python -m unittest tests.kernel.test_network_parser -v` — **39/39 PASS**, включая диагностический маршрут, доставку обычного UDP endpoint’у, обычную обработку probe-подобной нагрузки на другом порту, отказ некорректного probe, проверки runtime и alias.
- `python tools/host/build.py --out TEMP/stage713-udp-ingress-dispatch` — **EFI build PASS**, 9 компонентов; EFI **2 028 032 байта**, SHA-256 `b1785d7e367e656dad1baeaecf79bf3a04a43ecaafd580a5f7438e07cc893e88`; disk image **17 825 792 байта**, SHA-256 `4754ab585b90826b258d5afbe14a0056cf00c001226c338a6dac15284d586bdf`.
- QEMU/guest, аппаратный NIC, DMA/IRQ, LAN и тестовый компьютер не проверялись. Флешка и загрузочные носители не изменялись.

## Границы результата

Подтверждена программная kernel ingress композиция на native/GSL harness и включение исходника в обычный EFI образ. Не подтверждены реальные RX/TX, PCI-допуск устройства, DMA-изоляция сетевого устройства, CPL3 API/полномочия и сетевой обмен с удалённым компьютером. UI-09 частично реализован.

## Изменённые файлы

- `src/kernel/core/platform_network.gsl` — 1821 строк.
- `tests/kernel/test_network_parser.py` — 1135 строк.
- `docs/stages/KERNEL_STAGE_713.md` — 36 строк.
- `docs/reports/control-center/UI-09-NETWORK-INGRESS-713.md` — 22 строк.
- `docs/roadmap/KERNEL_CHECKLIST.md` — 909 строк.
- `docs/roadmap/KERNEL_ROADMAP.md` — 148 строк.
- `CHANGELOG.md` — 4537 строк.
- `work/control-center/UI-09-NETWORK-task.json` — 10 строк.
- `work/control-center/UI-09-NETWORK-stage.json` — 6 строк.
- `TEMP/stage713-udp-ingress-dispatch/build-report.json` — 237 строк.

Предэтапный Office Git snapshot: `0fa8bbad9a06f0cb85f556aa22b66602567d6552`.
