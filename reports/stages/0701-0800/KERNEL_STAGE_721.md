# Этап 721 — безопасный разбор Ethernet II/ARP IPv4

**Дата:** 27 ноября 2026 года  
**Направление:** UI-09 — сетевая архитектура ядра  
**Статус:** native parser-проверки и EFI build PASS; ingress/NIC/LAN не подключены.

## Результат

В `src/kernel/core/platform_network.gsl` добавлен GSL action для разбора Ethernet II/ARP IPv4. Он проверяет полный 42-байтовый минимум кадра, Ethernet type `0x0806`, hardware type Ethernet, protocol IPv4, размеры адресов 6/4, операции request/reply, совпадение Ethernet source MAC и ARP sender MAC, непротиворечивость адресов и диапазон результата.

Парсер отвергает нулевой или multicast sender MAC, broadcast/multicast sender IPv4 (кроме `0.0.0.0` ARP probe), broadcast/multicast/нулевой target IPv4 и неподдерживаемые форматы. Он записывает пять полей результата (операция, sender MAC/IP, target MAC/IP) только после проверки всего кадра. Probe с нулевым sender IP можно распознать, но последующая политика neighbor cache обязана не обучаться по такому пакету.

Добавлен native harness: валидные ARP request/reply и probe, недопустимые типы/opcode/длины/адреса/MAC mismatch, короткие буферы и alias. Реальный ingress пока обрабатывает только IPv4/UDP; новый ARP action в него не подключён.

## Проверки

- Три точечных ARP сценария — PASS, 3/3.
- `python -m unittest tests.kernel.test_network_parser -v` — PASS, 47/47.
- `python tools/host/build.py` — PASS, 9 компонентов. EFI: 2 039 296 байт, SHA-256 `96ae8d5b51733d7f0413bdfa4aab94dba7951065ee2480aa1f33f6395eb589fd`; disk image: 17 825 792 байта, SHA-256 `da7b413271d42da3964da4e28f0f79d1f6479d4a9370ea89293dce3ead814652`.

UI-09 остаётся открытым. Neighbor cache, ARP ingress/ответы, сетевой драйвер, BAR/IRQ leases, production DMA/IOVA, QEMU/NIC и физическая сеть этим этапом не реализованы и не проверялись. Bus Master и DMA для NIC не включались.

Предэтапный Office snapshot: `86594f14578add4619bc6b78ef173d1e74f00807`.

Подробная инвентаризация — в отчёте Control Center (материал в рабочем архиве).
