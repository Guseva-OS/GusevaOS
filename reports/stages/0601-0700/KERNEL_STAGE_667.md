# Этап 667 — DEV-04: отображение Intel VT-d и чтение возможностей

**Статус:** PASS в Intel, без-IOMMU и AMD QEMU-профилях. DEV-04 остаётся частично реализованным.

## Цель

Передать проверенную UEFI DMAR DRHD register base ядру, отобразить регистровую страницу Intel VT-d как supervisor-only RW/UC/NX и после переключения на собственный CR3 прочитать только VER, CAP и ECAP. Управляющие регистры не записывать, DMA remapping не включать.

## Реализация

- UEFI bridge экспортирует register base только после успешной проверки DMAR; невалидные/неподдерживаемые данные очищают адрес.
- Ядро проверяет выравнивание и диапазон адреса, учитывает пересечения с образом и framebuffer, добавляет UC PTE и использует существующую таблицу листьев, если диапазон 2 МиБ уже разбит для LAPIC/IOAPIC.
- Для отдельного диапазона 2 МиБ дополнительная таблица листьев выделяется и обнуляется только при необходимости. Это исправило найденную приёмкой ошибку: ранее заранее выделенная, но не подключённая таблица числилась среди выделенных страниц.
- После активации kernel CR3 проверяются права каждой ступени отображения и PTE (supervisor, RW, PCD/PWT, NX, identity mapping), затем читаются VER/CAP/ECAP. В регистры не пишется.
- Host acceptance включает обнаруженную VT-d страницу в независимую проверку таблиц и сверяет маркеры mapping/probe и значения capability-регистров.

## Проверки

Свежая сборка:

```text
python tools/host/build.py --platform-case mouse-identify-transport --out TEMP/dev04-vtd-probe
```

Результат сборки: PASS, PE32+ EFI, образ SHA-256 `8ca3b0ae3197858a94eb8b5635fc2ccb8754cec264dd96d01c606b8371af6ca9`, EFI SHA-256 `9b4d2e31ad490d48ea444b3c7653312e50ec61d1dd4743c9e9c5f89bf47564e4`.

| QEMU-профиль | Результат |
|---|---|
| `--iommu-profile intel` | PASS; DMAR 1 DRHD; VT-d UC PTE принят независимым verifier; VER=`0x10`, CAP=`0x80d2008c222f0606`, ECAP=`0xf00f4a`; регистры не записывались |
| `--iommu-profile none` | PASS; отсутствие IOMMU сохраняет загрузку и DMA lockdown |
| `--iommu-profile amd` | PASS; IVRS обнаружен, Intel-only VT-d probe пропущен |

Все сценарии: QEMU 11.1, q35/TCG, UEFI, 128 MiB, 1 CPU. Машинные отчёты и логи сохранены в `TEMP/dev04-vtd-probe/`; сводный инвентарь — TEMP/stage667-vtd-probe-artifact-inventory.md (материал в рабочем архиве).

Предэтапный Office Git snapshot: `80c2417ced4b2fc2f2d92997dde1dfa7498e220b` (`667 — DEV-04: UC-отображение и чтение возможностей Intel VT-d`).

## Границы результата

Подтверждены только безопасное отображение одной Intel VT-d register page и read-only capability probe в QEMU. Командные регистры, включение IOMMU/remapping, domain/page-table programming, DMA-buffer allocator, все варианты адресных пересечений и физическое оборудование не проверены. DEV-04 не закрывается.
