# Этап 736 — UI-09: привязка IPv4 ingress к интерфейсу

**Дата:** 27 ноября 2026 года  
**Статус:** реализация, native-регрессия и EFI build PASS; гостевой NIC не проверялся.

## Задача

Не допускать доставки IPv4/UDP пакета в общий UDP endpoint только на основании его destination port. Кадр должен быть адресован конкретному сетевому интерфейсу, через который он поступил.

## Реализация

- Ethernet ingress сначала разбирает кадр и проверяет destination IPv4 из разобранного заголовка.
- Destination MAC кадра читается из Ethernet header.
- В общий UDP dispatcher кадр передаётся только при точном совпадении destination MAC и IPv4 с профилем ingress-интерфейса. Иначе возвращается `IPC_DENIED` до lookup/изменения UDP inbox.
- ARP сохраняет существующий отдельный путь: запросы/broadcast обрабатываются ARP ingress и проверяются по адресу интерфейса.

## Проверки

- `python -m unittest tests.kernel.test_network_parser -v` — **69/69 PASS**.
- Сквозной syscall 90: валидные, но адресованные другому IPv4 или MAC кадры отклонены; syscall 84 вернул `IPC_EMPTY`; PMM free-page accounting не изменился. Корректный пакет затем доставлен прежнему endpoint.
- `python tools/host/build.py --out TEMP/stage736-build` — **PASS**, 9 компонентов; `boot_test=not run by build.py`.
- EFI: 2 071 040 байт, SHA-256 `e6fb9f65033c1ea85f9c9e529c3f8f921b54a2c50d3f71e12ad8a1a2c996180f`.
- Образ диска: 17 825 792 байта, SHA-256 `1b2bf55bf8a923d4af7fc7f3735602a61c7d98768528a9fa4d0e1643cbeede9c`.
- QEMU NIC и отдельный тестовый компьютер не запускались; PCI BAR/IRQ, DMA/IOVA и физическая сеть не проверялись.

## Границы

Проверяется адрес назначения в текущем интерфейсном профиле и общий UDP путь. Этап не подтверждает физическую достоверность MAC, корректность NIC RX, аппаратные фильтры, фрагментацию/маршрутизацию между интерфейсами или DMA безопасность. UDP destination broadcast/multicast не принимается этим unicast endpoint-путём. UI-09 остаётся частично реализованным.

**Предэтапный Office snapshot:** `5cd89b3eb72be24b89be2c241678ee3aa9001fa3` (`736 — UI-09 interface-bound IPv4 ingress`).

## Изменённые файлы

Полный список файлов и точные line counts даны в отчёте Control Center для этапа.
