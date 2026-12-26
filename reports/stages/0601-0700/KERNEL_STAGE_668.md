# Этап 668 — DEV-04: отдельный Intel VT-d MMIO диапазон и отказ readback

**Статус:** PASS в QEMU fault-injection сценарии и трёх штатных IOMMU-профилях. DEV-04 остаётся частично реализованным.

## Цель и изменение

Штатный QEMU VT-d base (`0xFED90000`) использует тот же 2 МиБ диапазон, что IOAPIC, поэтому Stage 667 не проходил ветку дополнительной таблицы листьев. Добавлен QEMU-only профиль `--iommu-test vtd-separate`: после проверки реальной DMAR/DRHD metadata он перенаправляет только тестовый register base на незанятый `0xF0000000`. Ядро строит для него отдельную supervisor UC/NX таблицу, проверяет PTE, получает недопустимый register readback, отклоняет probe и продолжает загрузку с DMA выключенным.

Проверка PTE теперь журналируется до чтения регистра: отрицательный readback не скрывает того, что адресное отображение прошло самостоятельную проверку.

## Результаты

- `py_compile` для `tools/host/build_impl.py` и `tools/host/qemu_acceptance.py` — PASS.
- QEMU-only `vtd-separate`: PASS; injected base `0xF0000000`; отдельная leaf table присутствует; независимый verifier подтвердил 13 таблиц, identity mapping, supervisor-only, RW/PCD/PWT/NX; readback отвергнут; DMA remapping выключен; faults=0, live component resources=0.
- На свежей обычной сборке QEMU Intel, no-IOMMU и AMD профили — PASS. Intel capability values: VER=`0x10`, CAP=`0x80d2008c222f0606`, ECAP=`0xf00f4a`; регистры не записывались.
- Все QEMU-прогоны: QEMU 11.1, q35/TCG/UEFI, 128 MiB, 1 CPU.

```text
python tools/host/build.py --platform-case mouse-identify-transport --iommu-test vtd-separate --out TEMP/dev04-vtd-separate
python tools/host/qemu_acceptance.py --build TEMP/dev04-vtd-separate --iommu-profile intel
python tools/host/build.py --platform-case mouse-identify-transport --out TEMP/dev04-vtd-current
python tools/host/qemu_acceptance.py --build TEMP/dev04-vtd-current --iommu-profile intel
python tools/host/qemu_acceptance.py --build TEMP/dev04-vtd-current --iommu-profile none
python tools/host/qemu_acceptance.py --build TEMP/dev04-vtd-current --iommu-profile amd
```

Injected image SHA-256: `6e087523ffbf3850264a059b7563cd50e285085d09eeb9ee3d5bc3e41e66b00b`. Штатный образ и машинные результаты перечислены в инвентаре этапа 668 (материал в рабочем архиве).

Предэтапный Office Git snapshot: `00a9b9037fdf2598708ebdb257c557cdcd2e0f61` (`668 — DEV-04: проверка отдельного VT-d MMIO диапазона`).

## Границы

`0xF0000000` — тестовая подмена адреса после ACPI discovery, а не реальный VT-d регистр; она проверяет отдельное отображение и safe-rejection ветку, но не физический аппаратный отказ контроллера. IOMMU command registers не записывались, remapping и DMA-buffer allocator не реализованы. DEV-04 не закрывается; физическую приёмку выполняют на отдельном тестовом компьютере.
