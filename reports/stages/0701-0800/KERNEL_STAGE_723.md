# Этап 723 — ARP ingress и neighbor cache

**Дата:** 27 ноября 2026 года  
**Направление:** UI-09 — сетевая архитектура ядра  
**Статус:** native-проверки и EFI build PASS; гостевая и физическая сеть не проверялись.

## Результат

Добавлена общая точка входа Ethernet II. Она направляет ARP (`0x0806`) в GSL ARP ingress и neighbor cache, IPv4 (`0x0800`) — в существующий UDP dispatcher; остальные EtherType отклоняются. UDP-путь оставлен без изменений.

ARP ingress проверяет размер и неперекрытие runtime/frame/scratch, валидность runtime и cache, затем вызывает ARP IPv4 parser. Валидный request считается обработанным без обучения соседскому MAC. Reply меняет запись только при совпадении generation-qualified interface handle, ожидаемого sender IPv4, локальных target IPv4/MAC и срока pending запроса. Некорректные, unsolicited и адресованные другому IPv4 ответы не меняют кэш.

## Проверки

- `python -m unittest tests.kernel.test_network_parser -v` — PASS, 53/53.
- Новые сценарии подтвердили обучение только подходящим reply, отказ reply с чужим target IPv4, отсутствие обучения по ARP request, прохождение IPv4/UDP в прежнюю ветку, отказ неизвестного EtherType и короткого кадра.
- `python tools/host/build.py` — PASS, 9 компонентов. EFI payload: 2 044 416 байт, SHA-256 `99141667ac8148ee0e4b24ddca4c091b9e50c116b698a42ac28700801c74e8e2`; образ диска: 17 825 792 байта, SHA-256 `fcff659098f5e8c5b1201445c85b834546596946d858012292dfc6707bf3597c`.

## Ограничения

Это проверка GSL runtime через native harness и host build. QEMU, физический NIC, IRQ, DMA и LAN не проверялись. ARP request/reply не отправляются через NIC; сетевой интерфейс и его локальные параметры передаются ingress как входные значения, а `now`/lifetime не связаны с системным таймером. PCI Bus Master и DMA NIC не включались. UI-09 остаётся открытым.

Предэтапный Office snapshot: `cd92f43c4385d3c5fe4309cee2c9eb04f8d0608a`.

Подробный перечень файлов и артефактов приведён в отчёте Control Center (материал в рабочем архиве).
