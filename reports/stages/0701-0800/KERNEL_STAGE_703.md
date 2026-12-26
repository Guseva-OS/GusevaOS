# Этап 703 — UI-09: UDP TX frame builder в ядре

**Статус:** ограниченный Ethernet II/IPv4/UDP builder реализован; 17 native-сценариев PASS; EFI build PASS. UI-09 остаётся открытым.

## Реализация

Добавлено действие `сеть_udp_кадр_сформировать` в `src/kernel/core/platform_network.gsl`. Оно получает kernel buffers, MAC/IP адреса, UDP порты и payload; формирует Ethernet II, IPv4 header и UDP datagram; считает IPv4 и UDP checksum; возвращает фактическую длину wire frame без внутреннего выравнивания.

Builder ограничивает UDP payload 1472 байтами. До первой записи проверяет aligned output, достаточный padded capacity, ненулевые порты, диапазон IPv4/MAC адресов, переполнение pointer arithmetic и отсутствие пересечения payload/output. IPv4 fragment/flags заданы фиксированно для текущего базового профиля; VLAN, ARP, TCP, fragmentation и реальный NIC driver не реализованы.

## Проверка

- `python -m unittest tests.kernel.test_network_parser -v` — **17/17 PASS**: предыдущие 15 parser/registry/queue/dispatch сценариев плюс TX round-trip обратно через parser и atomic refusal для short/aliased output.
- `python tools/host/build.py --out TEMP/stage703-net-udp-tx` — **EFI build PASS**, 9 компонентов; EFI SHA-256 `304e42ad2f70817f069151b391ef7c56a908fca3a626cdf4bffed2017215d631`; image SHA-256 `88bbaa89eac784030f6f5e6551d12dbf0a05d5c4e9d04c7bb6d1571c98620af6`.
- QEMU/guest, NIC TX/RX, DMA, IRQ и LAN не запускались. USB/флешка не изменялись.

## Граница и следующий шаг

Это только kernel frame builder; он не отправляет кадр на NIC. Не реализованы endpoint→queue routing state в runtime, CPL3 `send/receive` API, сетевое полномочие/политика, runtime NIC драйвер и безопасные DMA buffers. Продолжение — связать endpoint с очередями и оформить безопасную сетевую службу/IPC интерфейс; аппаратный RX/TX ждать production DMA/IOVA и BAR/IRQ lease. Флешку пока не трогать.

## Файлы

- `src/kernel/core/platform_network.gsl` — parser, UDP endpoint registry, RX queue/dispatch и TX builder, 734 строки.
- `tests/kernel/test_network_parser.py` — native harness parser/registry/queue/RX/TX, 398 строк.
- `docs/roadmap/KERNEL_CHECKLIST.md` — UI-09, 909 строк.
- `docs/roadmap/KERNEL_ROADMAP.md` — сводка, 130 строк.
- `docs/architecture/PLATFORM_DEVICE_INVENTORY.md` — аппаратная граница, 38 строк.
- `CHANGELOG.md` — запись этапа, 4474 строки.
- `docs/stages/KERNEL_STAGE_703.md` — этот отчёт, 33 строки.
- `docs/reports/control-center/UI-09-NETWORK-TX-FRAME-703.md` — отчёт CRM, 9 строк.
- `work/control-center/UI-09-NETWORK-stage.json` — запись этапа, 6 строк.

Предэтапный Office Git snapshot: `16a6510be668d20a0393907a3451d59a7279bba7`.
