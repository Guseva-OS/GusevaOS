# Этап 665 — DEV-04: отказ на некорректной структуре ACPI IOMMU

**Статус:** PASS в целевых QEMU-профилях. DEV-04 остаётся частично реализованным.

## Цель

Отделить проверку структуры DMAR/IVRS от проверки checksum: изменить длину первой аппаратной записи на недопустимую для её типа, пересчитать checksum таблицы и проверить, что production-парсер отклоняет запись, очищает метаданные IOMMU, оставляет DMA закрытым и продолжает загрузку.

## Изменения

- `--iommu-test` поддерживает `dmar-structure` и `ivrs-structure`.
- Тестовая сборка выставляет длину первой DRHD/IVHD в 4 байта, затем пересчитывает checksum всей ACPI-таблицы. Это оставляет checksum валидной и проверяет типовой минимум структуры (DRHD — 16 байт, IVHD — 24 байта).
- QEMU acceptance требует явный маркер инъекции с валидной checksum, отказ парсера и маркер нулевых IOMMU metadata.
- Вне тестовых сборок parser не менялся.

## Проверки

Сборки:

```text
python tools/host/build.py --platform-case mouse-identify-transport --iommu-test dmar-structure --out TEMP/dev04-dmar-structure
python tools/host/qemu_acceptance.py --build TEMP/dev04-dmar-structure --iommu-profile intel
python tools/host/build.py --platform-case mouse-identify-transport --iommu-test ivrs-structure --out TEMP/dev04-ivrs-structure
python tools/host/qemu_acceptance.py --build TEMP/dev04-ivrs-structure --iommu-profile amd
```

Обе сборки создали EFI PE32+ и прошли QEMU 11.1 q35/TCG/UEFI, 128 МиБ, 1 CPU. DMAR с некорректным DRHD и валидной checksum отклонён; IVRS с коротким IVHD и валидной checksum отклонён. В обоих случаях отчёт подтверждает `table_rejected=true`, `iommu_enabled=false`, `dma_remapping_enabled=false`; загрузка завершается штатно, компонент освобождает 14 страниц, faults=0, live resources=0.

EFI SHA-256: DMAR `acddebfcc0244314bd3bb65d21bec2a4e376fda38f9e5e13e1d1ab39d3d5a805`; IVRS `192b4bd332fb636267817a64c2e92b1236a7cea34b48b5cf740a2144192bc255`.

Образы: DMAR `d872a6c243afb796909fb2e5baf0e5d4f408d54b2dda52e595c61d3bee618d66`; IVRS `d29a553f44156e8011d155b00b744ea3582ab90f5640bcde53bd81f318ed8542`.

## Границы результата

Этап проверяет отказы на минимальной длине одной записи DRHD и IVHD. Он не подтверждает все разновидности повреждённых записей, аппаратное включение IOMMU/remapping, DMA-buffer allocator, физическое оборудование или полную K8-регрессию. PCI Bus Master остаётся отключённым; DEV-04 не закрывается.

Предэтапный Office Git snapshot: `c7f76569be512bf26b15551220bf735232a3c8c2` (`665 — DEV-04: отказ на некорректной структуре ACPI IOMMU`).

Артефакты и их хеши: инвентарь этапа 665 (материал в рабочем архиве). Запись Control Center: DEV-04 этап 665 (материал в рабочем архиве).
