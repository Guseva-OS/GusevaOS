# Этап 666 — DEV-04: отказ на выходе DMAR/IVRS записи за границы таблицы

**Статус:** PASS в двух целевых QEMU-профилях. DEV-04 остаётся частично реализованным.

## Цель

Проверить границу вложенной структуры: запись DMAR/IVRS объявляет длину больше оставшихся байт родительской таблицы, при этом checksum самой таблицы остаётся корректной. Парсер должен отказать без публикации IOMMU metadata и безопасно продолжить загрузку с отключённым DMA.

## Изменения и проверки

- В `--iommu-test` добавлены режимы `dmar-overrun` и `ivrs-overrun`.
- Тестовая сборка меняет длину первой DRHD/IVHD на `0xFFFF`, пересчитывает checksum ACPI-таблицы и передаёт управление production parser.
- QEMU acceptance проверяет маркер инъекции, маркер отказа и отсутствие опубликованных IOMMU metadata.
- Intel DMAR и AMD IVRS сборки прошли QEMU 11.1 q35/TCG/UEFI, 128 МиБ, 1 CPU. Обе записи отвергнуты; загрузка продолжилась, `faults=0`, `live_component_resources=0`, освобождено 14 страниц. `iommu_enabled=false`, `dma_remapping_enabled=false`.

```text
python tools/host/build.py --platform-case mouse-identify-transport --iommu-test dmar-overrun --out TEMP/dev04-dmar-overrun
python tools/host/qemu_acceptance.py --build TEMP/dev04-dmar-overrun --iommu-profile intel
python tools/host/build.py --platform-case mouse-identify-transport --iommu-test ivrs-overrun --out TEMP/dev04-ivrs-overrun
python tools/host/qemu_acceptance.py --build TEMP/dev04-ivrs-overrun --iommu-profile amd
```

EFI SHA-256: DMAR `adfa8e9c0973436a41aef27e3d180f543fdaa7b600d4be42a808cb8fbdfc221b`; IVRS `7c1b6e27d8d16d557fe4754f30fe651244074b8ff51337b7b548fa046edb7dbe`.

Образы: DMAR `2e5a6bb084085ab1f325a6418e090365b5b4a134b4799473e6f524f0d3380427`; IVRS `9817279c5bb529d05371b79f76a99c93fc9e8a7ca64558f4e76bc17036e39ea1`.

## Границы

Подтверждён только выход одной записи за конец таблицы в синтетических QEMU-профилях. Не доказана безопасность каждой разновидности ACPI-записи или физической платформы. IOMMU remapping и DMA-buffer allocator не реализованы, поэтому DEV-04 остаётся открытым, Bus Master закрыт.

Предэтапный Office Git snapshot: `cbe15372a0c2b4e0a038a9da0cd4af8a5eb3442c` (`666 — DEV-04: отказ на выходе DMAR/IVRS записи за границы таблицы`).

Артефакты: инвентарь этапа 666 (материал в рабочем архиве). Запись Control Center: DEV-04 этап 666 (материал в рабочем архиве).
