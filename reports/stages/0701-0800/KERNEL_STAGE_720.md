# Этап 720 — сквозная доставка UDP до CPL3

**Дата:** 27 ноября 2026 года  
**Направление:** UI-09 — сетевая архитектура ядра  
**Статус:** сквозной native-сценарий PASS; QEMU и физическая сеть не проверялись.

## Результат

В `tests/kernel/test_network_parser.py` добавлен интеграционный сценарий, соединяющий уже существующие части сетевого пути: Ethernet/IPv4/UDP кадр проходит через `сеть_udp_пакет_обработать`, попадает в owner-bound очередь endpoint и читается прямым вызовом `p_syscall(84)`.

Сценарий создаёт CPL3-компонент с `network_udp`, UDP endpoint и маршрут, подготавливает User/RW/NX PTE и передаёт кадр с payload `HELLO`. Отказ на read-only PTE возвращает `IPC_BAD_POINTER`, сохраняя 64 байта назначения и запись FIFO. После восстановления разрешений syscall возвращает длину 5, метаданные `(sequence=1, source=192.168.50.10, destination=192.168.50.20, source port=49152, payload length=5, flags=1)` и `HELLO`. Повторное чтение возвращает `IPC_EMPTY`.

Это объединяет проверенные GSL-компоненты в одном native harness. Тест не исполнялся в CPL3/QEMU и использует сформированный host-тестом кадр, а не реальное NIC.

## Проверки

- `python -m unittest tests.kernel.test_network_parser.NetworkParserTests.test_ethernet_udp_ingress_reaches_cpl3_receive_syscall -v` — PASS, 1/1.
- `python -m unittest tests.kernel.test_network_parser -v` — PASS, 44/44.
- `python tools/host/build.py` — PASS, 9 компонентов. EFI: 2 037 760 байт, SHA-256 `c1eaf31a97a236eb69f566d8fb803b5a59d4d9ffa3998d42c2443c5b39995e44`; disk image: 17 825 792 байта, SHA-256 `aa8a8aa35102f191e0848b8140994585b9c7eae32c664712faa4c578fb790357`.

UI-09 не принимается: NIC RX/TX consumer, сетевой BAR/IRQ lease, production DMA/IOVA, аппаратная передача и удалённый диагностический канал остаются открытыми. DEV-04 по-прежнему запрещает включать Bus Master и отдавать устройству DMA-буферы до подтверждения полного контракта.

Предэтапный Office snapshot: `c134b970d1a360534e36ce1695b790aad3afdb1a`.

Подробная инвентаризация — в отчёте Control Center (материал в рабочем архиве).
