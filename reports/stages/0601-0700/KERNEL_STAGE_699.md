# Этап 699 — UI-09: native-приёмка Ethernet/IPv4/UDP parser

**Статус:** шесть native-сценариев PASS. Гостевая проверка и передача через NIC не выполнялись; UI-09 открыт.

## Результат

Создан узкий native harness для GSL-действия `сеть_ethernet_ipv4_udp_разобрать`. Он компилирует тот же `kernel.gsl` с `platform_network.gsl` в отдельную DLL и вызывает parser на собранных Ethernet/IPv4/UDP кадрах.

Проверены:

- корректный UDP без checksum (допустимый режим IPv4) и с ненулевой checksum; проверены извлечённые адреса, порты и диапазон payload;
- повреждённые IPv4 и UDP checksum;
- запрещённый фрагментированный пакет;
- усечённый кадр, output меньше 48 байт и перекрытие input/output.

Во всех отказных сценариях output buffer остался без изменений. Результат: `Ran 6 tests ... OK`.

## Границы

Проверка выполнялась на host-native компиляции GSL-механизма, а не в загруженном ядре. Она не подтверждает NIC, DMA, BAR/IRQ, аппаратную доставку, очереди, UDP listener, удалённый агент или доступ к сети. Эти части продолжаю делать до любых изменений флешки.

## Файлы

- `tests/kernel/test_network_parser.py` — новый native harness, 146 строк.
- `docs/architecture/PLATFORM_DEVICE_INVENTORY.md` — 38 строк, +1/−1.
- `docs/roadmap/KERNEL_CHECKLIST.md` — UI-09 и ограничения, 909 строк, +1/−1.
- `docs/roadmap/KERNEL_ROADMAP.md` — 122 строки, +2/−0.
- `CHANGELOG.md` — 4454 строки, +4/−0.
- `docs/stages/KERNEL_STAGE_699.md` — этот отчёт, 33 строки.
- `docs/reports/control-center/UI-09-NETWORK-PARSER-699.md` — отчёт CRM, 9 строк.
- `work/control-center/UI-09-NETWORK-stage.json` — событие этапа, 6 строк.

Предэтапный Office Git snapshot: `a5d3cfb2b298362211e7b77f31107ac7d70e2019`.
