# Этап 664 — DEV-04: обнаружение таблиц IOMMU в ACPI

**Статус:** PASS для обнаружения, структурной проверки и чистого отказа на повреждённой checksum DMAR/IVRS в QEMU. **DEV-04 остаётся частично реализованным.**

## Цель

На старте найти таблицу Intel DMAR или AMD IVRS через ACPI RSDT/XSDT, проверить контрольные суммы и границы записей, безопасно продолжить загрузку без IOMMU и сохранить DMA закрытым. Этап не включает настройку IOMMU или выдачу DMA-буферов.

## Реализация

- UEFI bridge выбирает XSDT для ACPI 2+ и использует проверенный RSDT как fallback; проверяет сигнатуру, длину, выравнивание массива указателей и checksum корневой таблицы.
- Для DMAR/IVRS проверяются длина и checksum таблицы, границы каждой структуры и аппаратные записи remapping unit. Для DRHD/IVHD проверяются минимальная длина, ненулевой и выровненный на страницу регистровый адрес; неоднозначные дублирующие таблицы отклоняются.
- Сохраняются тип таблицы, адрес и число обнаруженных блоков. Обнаружение только читает таблицы: не включает IOMMU, не отображает её MMIO и не меняет PCI Bus Master.
- Host QEMU acceptance получил профили `none`, `intel`, `amd`; каждый профиль требует ожидаемого boot-маркера и записывает `iommu-discovery-report.json`.
- Добавлены только-тестовые инъекции неверной checksum DMAR и IVRS. Штатный парсер отклоняет таблицу; отдельная гостевая проверка подтверждает, что тип, адрес и число блоков не публикуются.
- При первой сборке линковщик обнаружил обращение к отсутствовавшему `debug_u64`; логирование счётчика переключено на существующий UEFI `debug_hex_u64`, после чего сборка прошла.

## Проверки

Сборка:

```text
python tools/host/build.py --platform-case mouse-identify-transport --out TEMP/dev04-build
python tools/host/build.py --platform-case mouse-identify-transport --iommu-test dmar-checksum --out TEMP/dev04-dmar-bad
python tools/host/build.py --platform-case mouse-identify-transport --iommu-test ivrs-checksum --out TEMP/dev04-ivrs-bad
```

Результат: PASS, `platform_count=1`, UEFI PE32+, 4 042 752 байта. EFI SHA-256: `22b70b592de3ff683dff9bb196949fa30f554670f2f9060fa17c61d5b3c5b51d`; образ SHA-256: `2a45bf56f1b0b76322c8c18242fbf01f3d4c93bf45daf66379b00e495e95a787`.

Выполнены пять QEMU 11.1 q35/TCG/UEFI прогонов, 128 МиБ, 1 CPU:

| Команда | Результат |
|---|---|
| `python tools/host/qemu_acceptance.py --build TEMP/dev04-build --iommu-profile none` | PASS; таблица отсутствует, журнал сообщает `DMA remains disabled` |
| `python tools/host/qemu_acceptance.py --build TEMP/dev04-build --iommu-profile intel` | PASS; DMAR checksum/границы приняты, обнаружен 1 DRHD |
| `python tools/host/qemu_acceptance.py --build TEMP/dev04-build --iommu-profile amd` | PASS; IVRS checksum/границы приняты, обнаружены 2 IVHD |
| `python tools/host/qemu_acceptance.py --build TEMP/dev04-dmar-bad --iommu-profile intel` | PASS; тест испортил DMAR checksum, штатный парсер отказал, IOMMU metadata осталась очищенной |
| `python tools/host/qemu_acceptance.py --build TEMP/dev04-ivrs-bad --iommu-profile amd` | PASS; тест испортил IVRS checksum, штатный парсер отказал, IOMMU metadata осталась очищенной |

Во всех профилях QEMU дошёл до штатной остановки ядра; PCI DMA lockdown остался включённым. В выбранном CPL3-сценарии: 1 компонент, 14 страниц освобождены, faults=0, живых ресурсов не осталось.

Обычный образ имеет EFI SHA-256 `22b70b592de3ff683dff9bb196949fa30f554670f2f9060fa17c61d5b3c5b51d` и образ SHA-256 `2a45bf56f1b0b76322c8c18242fbf01f3d4c93bf45daf66379b00e495e95a787`. Инъекционные образы: DMAR `eaecfb68c23a8d432b6f352284731e1319aff293d44c222fd527c737f5504ba4`; IVRS `c2ac0032d9da5e8468c1ae2facb476bbf04250d7a66cb98765aa384eb6fc1f72`.

## Остаток DEV-04

Этап не закрывает DEV-04. Не реализованы и не проверены инициализация/включение remapping IOMMU, перевод DMA в режим с аппаратной изоляцией, безопасный DMA-buffer allocator и отказовые сценарии повреждённых DMAR/IVRS. Нет проверки физического оборудования и полной K8-регрессии. До этих работ устройства не получают DMA-буферы; текущая безопасная политика — блокировать Bus Master.

## Изменённые файлы

- `src/boot/uefi/x86_64/uefi_entry.S` — раннее обнаружение, проверка и диагностические маркеры ACPI DMAR/IVRS.
- `tools/host/build_impl.py` — отдельные тестовые образы с повреждённой checksum DMAR/IVRS.
- `tools/host/qemu_acceptance.py` — IOMMU-профили QEMU и проверяемый JSON-отчёт.
- `docs/roadmap/KERNEL_CHECKLIST.md`, `docs/roadmap/KERNEL_ROADMAP.md`, `CHANGELOG.md` — статус DEV-04 и запись результата.
- `docs/reports/control-center/DEV-04-IOMMU-ACPI-DISCOVERY-664.md` — запись для карточки Control Center.
- `TEMP/stage664-artifact-inventory.md` — хеши, размеры, строки и проверочные артефакты.

Предэтапный Office Git snapshot: `6791273db9daaf4b568b5f150a24f16bcdf39874` (`office/backup/stage-snapshots`).
