# Этап 739 — UI-09: read-only PCI BAR inventory для сетевой функции

**Предэтапный Office Git snapshot:** `bc768658c81bef4dd435a045e7cba1a8fe0a56ae` (`739 — read-only PCI BAR inventory для NIC`).

## Результат

- PCI scan считывает header type и шесть текущих BAR dword-ов только для функции класса 02h, после PCI lockdown с Bus Master off. Конфигурационные регистры не записываются.
- Kernel-owned NIC registry v2 хранит BDF, PCI identity, command, header type и шесть сырых BAR значений в 120-байтовой записи. Capacity остаётся 32 функции в одной странице 4096 байт.
- Новый GSL-декодер распознаёт I/O BAR, 32-bit MMIO, 64-bit MMIO пары и legacy below-1MiB memory BAR. Он отклоняет зарезервированный тип, зарезервированный бит I/O BAR, неправильный upper dword и 64-bit BAR в последнем слоте. Валидатор реестра пропускает upper dword парной 64-bit записи.
- Добавлен read-only порядок сборки полного BAR списка; PCI config registers функции не записываются; size-probe не делается. Новые драйверские полномочия/lease не выдаются.

## Проверки

- `python -m unittest tests.kernel.test_network_parser -q` — **72/72 PASS**. Проверены допустимые I/O/32-bit/64-bit/legacy форматы, некорректные pairing/reserved cases, malformed inventory отказ, существующие UDP/ARP сценарии. PCI-реестр в нативном harness синтетический; физическое чтение конфигурации устройства этой проверкой не подтверждается.
- `python tools/host/build.py --out TEMP/stage739-pci-bar-inventory` — **success**, 9 компонентов; EFI 2 076 672 байт, SHA-256 `3fc7f58c53d0375313cbd3999cb82cb2435cbe54a83dd45b7a11db4ae7295e60`; disk image 17 825 792 байта, SHA-256 `0184b4aad05307f43bdea181c1515f17fea0fd8ca02c31177874845b0324abb3`. `boot_test=not run by build.py`. QEMU/guest не запускался.

## Ограничения и следующий шаг

Снимок BAR отражает назначенный base/type, но не aperture size. Поэтому lease до сих пор не может быть доказанно ограничена реальным диапазоном ресурса именно этого BDF. Следующий этап должен определить безопасный способ получить размер и связать объявление ресурса с BDF/BAR, не активируя NIC и не выдавая лишние адреса. IRQ, production DMA/IOVA, hardware RX/TX, LAN и удалённый канал остаются открытыми. UI-09 — частично реализован.

## Изменённые файлы и объём

| Файл | Итог строк | Изменено относительно snapshot | Назначение |
|---|---:|---:|---|
| `src/kernel/core/platform_dma.gsl` | 610 | +87 / −20 | PCI BAR reads, формат registry v2, валидатор/декодер BAR |
| `tests/kernel/test_network_parser.py` | 2567 | +46 / −2 | Сценарии BAR encoding и повреждённого NIC inventory |
| `docs/sdk/GUSEVA_SYSTEM_ABI.md` | 105 | +1 / −1 | Зафиксирована граница BAR snapshot vs lease |
| `docs/architecture/РЕЕСТР_АРХИТЕКТУРНЫХ_РЕШЕНИЙ.md` | 176 | +13 / −1 | ADR-NET-03 обновлён; ADR-NET-04 добавлен |
| `docs/roadmap/KERNEL_ROADMAP.md` | 164 | +1 / −1 | Последнее подтверждённое состояние |
| `docs/roadmap/KERNEL_CHECKLIST.md` | 911 | +3 / −1 | UI-09 обновлён; этап 739 добавлен |
| `CHANGELOG.md` | 4718 | +7 / −0 | Запись этапа 739 |
| `docs/stages/KERNEL_STAGE_739.md` | 35 | создан | Отчёт этапа |
| `docs/reports/control-center/UI-09-NETWORK-PCI-BAR-INVENTORY-739.md` | 23 | создан | История карточки |

Сборка и manifest лежат в `TEMP/stage739-pci-bar-inventory/`.
