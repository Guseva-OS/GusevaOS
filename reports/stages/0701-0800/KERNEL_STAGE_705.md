# Этап 705 — UI-09: RX dispatch по kernel endpoint routes

**Статус:** внутренний route-based RX dispatch реализован; 21/21 native-сценарий PASS; EFI build PASS. UI-09 остаётся открытым.

## Реализация

Добавлено действие `сеть_udp_кадр_доставить_по_маршруту` в `src/kernel/core/platform_network.gsl`. Оно сначала валидирует listener и route tables и проверяет, что scratch-область результата не пересекается с ними. Затем разбирает Ethernet II/IPv4/UDP, находит listener по destination port, проверяет владельца и generation handle и само разрешает адрес/размер inbox через kernel route table. Caller больше не указывает очередь для доставки.

Отсутствующий listener или route возвращает `IPC_STALE`; некорректный кадр отклоняется; alias scratch/table даёт отказ до обработки. Перед enqueue повторно используется прежний dispatch, который проверяет владельца, endpoint, порт и queue descriptor.

## Проверка

- `python -m unittest tests.kernel.test_network_parser -v` — **21/21 PASS**. Добавлены route-based delivery, отсутствие mapping и alias refusal. Во время проверки был выявлен и исправлен важный unsigned sentinel дефект: `IPC_STALE` нельзя проверять условием `> 0`, иначе он интерпретируется как указатель.
- `python tools/host/build.py --out TEMP/stage705-net-routed-rx` — **EFI build PASS**, 9 компонентов; EFI SHA-256 `beb7d7b90719ea2278151cfc4c1ca8f18f7a123e7d701126f9149562b0e36082`; image SHA-256 `8c611d2c51003e5218ca3eabdbdd3a5e0456848d90f79c130ed725c44518ef87`.
- QEMU/guest, NIC TX/RX, DMA, IRQ и LAN не запускались. USB/флешка не изменялись.

## Граница

Это kernel-internal RX routing. CPL3 syscall/IPC интерфейс и политика сетевых полномочий, реальный драйвер NIC, BAR/IRQ lease, production DMA/IOVA и сетевой обмен с физическим компьютером ещё не реализованы или не проверены. Следующий шаг — безопасный CPL3-facing socket send/receive ABI и lifecycle интеграция; затем драйверный путь допускается только после production DMA контракта.

## Файлы

- `src/kernel/core/platform_network.gsl` — 994 строки; parser, listeners, bounded inbox, TX builder и route-based RX.
- `tests/kernel/test_network_parser.py` — 502 строки; native harness, 21 сценарий.
- `docs/roadmap/KERNEL_CHECKLIST.md` — 909 строк; UI-09 частично реализован.
- `docs/roadmap/KERNEL_ROADMAP.md` — 134 строки; актуальная сводка.
- `CHANGELOG.md` — 4487 строк; запись этапа 705.
- `docs/stages/KERNEL_STAGE_705.md` — этот отчёт, 32 строки.
- `docs/reports/control-center/UI-09-NETWORK-ROUTED-RX-705.md` — отчёт Control Center, 9 строк.
- `work/control-center/UI-09-NETWORK-stage.json` — CRM-событие, 6 строк.

Предэтапный Office Git snapshot: `10a430077acce5bdcf8c0c439f2f282b9720d7fa`.
