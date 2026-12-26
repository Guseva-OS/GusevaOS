# Этап 706 — UI-09: owner-bound kernel UDP TX service

**Статус:** контролируемое формирование ответа из зарегистрированного endpoint реализовано; 22/22 native-сценария PASS; EFI build PASS. UI-09 остаётся открытым.

## Реализация

Добавлено действие `сеть_udp_ответ_сформировать` в `src/kernel/core/platform_network.gsl`. Оно проверяет, что endpoint существует и принадлежит заданному владельцу, а его route binding активен. Source UDP port читается ядром из listener registry; вызывающий код не может подменить его параметром. После preflight output range к endpoint применяется Ethernet II/IPv4/UDP builder с checksum. Output не может пересекать listener/route tables; короткий буфер и alias отклоняются до записи.

Это внутренний kernel API. Исходные MAC/IP в будущем должны приходить из trusted NIC/network configuration, а payload — после безопасного copy-in syscall wrapper. Текущая функция сама NIC не запускает и кадр не отправляет.

## Проверка

- `python -m unittest tests.kernel.test_network_parser -v` — **22/22 PASS**. Проверены wire frame round-trip через parser, извлечение исходного порта из endpoint, отказ чужому владельцу, short output, alias output и закрытая route.
- `python tools/host/build.py --out TEMP/stage706-net-endpoint-tx` — **EFI build PASS**, 9 компонентов; EFI SHA-256 `063710ade9ae3cf7cea647e2e458c3e3fd9b3a265baaffa75030237b317fc939`; image SHA-256 `7ad1c9c7c3e83b82d9f7105b9bccee6579b47e4f1f6df692e5ac097e26c4f2b2`.
- QEMU/guest, NIC TX/RX, DMA, IRQ и LAN не запускались. USB/флешка не изменялись.

## Граница

Реализованы ядровые primitives для endpoint registration, bounded RX inbox, route-based RX delivery и owner-bound TX frame construction. Пока отсутствуют CPL3 send/receive syscalls и сетевые полномочия, TX descriptor queue, runtime driver RX/TX, BAR/IRQ lease и production DMA/IOVA. UI-09 остаётся открытым; перед сетевым взаимодействием с тестовым ПК нужна безопасная DMA/driver цепочка и отдельная гостевая проверка.

## Файлы

- `src/kernel/core/platform_network.gsl` — 1035 строк: parser, listeners, bounded inbox, route RX и owner-bound TX.
- `tests/kernel/test_network_parser.py` — 533 строки, 22 native-сценария.
- `docs/roadmap/KERNEL_CHECKLIST.md` — 909 строк; UI-09 отмечен частично реализованным.
- `docs/roadmap/KERNEL_ROADMAP.md` — 136 строк; актуальная сводка.
- `CHANGELOG.md` — 4493 строки; запись этапа 706.
- `docs/stages/KERNEL_STAGE_706.md` — этот отчёт, 32 строки.
- `docs/reports/control-center/UI-09-NETWORK-ENDPOINT-TX-706.md` — отчёт Control Center, 9 строк.
- `work/control-center/UI-09-NETWORK-stage.json` — CRM-событие, 6 строк.

Предэтапный Office Git snapshot: `6fd884e367af358c7b8f040c6c2a03ce056222e9`.
