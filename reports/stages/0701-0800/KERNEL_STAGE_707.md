# Этап 707 — UI-09: bounded kernel NIC TX queue

**Статус:** kernel TX FIFO и связанный endpoint reply path реализованы; 25/25 native-сценариев PASS; EFI build PASS. UI-09 остаётся открытым.

## Реализация

Добавлена bounded per-endpoint TX FIFO в `src/kernel/core/platform_network.gsl`. Кольцевая очередь ограничена 8 слотами, кадр — 1518 байтами; каждый экземпляр закреплён за владельцем и полным generation handle endpoint. `сеть_nic_tx_очередь_поместить` копирует кадр в очередь только при kernel authorization и совпадении owner/endpoint. Consumer читает head без удаления через peek и подтверждает завершение через commit; неверный token, владелец или endpoint не двигают FIFO.

Добавлен `сеть_udp_ответ_в_tx_очередь`: он формирует checksum-protected UDP reply с source port из live listener, затем помещает кадр в соответствующую очередь. Очередь не удаляет запись до commit. Это служебный kernel интерфейс; user pointer или CPL3 разрешение здесь не принимаются.

## Проверка

- `python -m unittest tests.kernel.test_network_parser -v` — **25/25 PASS**. Включает FIFO full/peek/commit, owner/generation refusal, invalid alias, short/overlapping output и сквозной endpoint reply → TX queue → parser.
- `python tools/host/build.py --out TEMP/stage707-net-tx-queue` — **EFI build PASS**, 9 компонентов; EFI SHA-256 `074a712c07695a7699133b36f704fa84ffe42e3d3dc46669a6b17ea24d4c077b`; image SHA-256 `8e784736e4763e3174ab2e137c61cc33bb38d0bba010cc2103f2f02cc710c9b7`.
- QEMU/guest, физический NIC, DMA, IRQ и LAN не запускались. USB/флешка не изменялись.

## Граница

Очередь пока не подключена к реальному NIC consumer и production DMA path. Нет CPL3 socket syscalls/IPC и политики сетевых полномочий; MAC/IP должны в будущем задаваться доверенной NIC/network configuration, а пользовательский payload — проходить безопасный copy-in. UI-09 не закрыт.

## Файлы

- `src/kernel/core/platform_network.gsl` — 1304 строки; network primitives и bounded TX FIFO.
- `tests/kernel/test_network_parser.py` — 648 строк, native harness 25 сценариев.
- `docs/roadmap/KERNEL_CHECKLIST.md` — 909 строк; UI-09 остаётся частично реализованным.
- `docs/roadmap/KERNEL_ROADMAP.md` — 138 строк; сводка этапа 707.
- `CHANGELOG.md` — 4499 строк; запись этапа 707.
- `docs/stages/KERNEL_STAGE_707.md` — этот отчёт, 32 строки.
- `docs/reports/control-center/UI-09-NETWORK-TX-QUEUE-707.md` — отчёт Control Center, 9 строк.
- `work/control-center/UI-09-NETWORK-stage.json` — CRM-событие, 6 строк.

Предэтапный Office Git snapshot: `0e756046e75179cb3b30841e62a4ba24a1f76616`.
