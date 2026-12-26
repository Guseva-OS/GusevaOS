# Этап 642 — IRQ-08: разбор MADT Interrupt Source Override

**Дата:** 23 ноября 2026 года  
**Карточка Control Center:** `IRQ-08-APIC-UP-639`  
**Предэтапный Office Git snapshot:** `9faeed0541413e7ee6d75267dca797fbf0c0dd1d` (`office/backup/stage-snapshots`, локальная/удалённая ссылки совпали)  
**Итог:** разбор штатных ISA overrides подтверждён; IRQ-08 остаётся открытым.

## Что изменено

- UEFI разбирает MADT type 2 фиксированной длины 10 байт. Для ISA bus 0 сохраняет IRQ source, GSI и MPS INTI flags в таблице на 16 источников; прочие типы шин пропускаются.
- Отклоняются IRQ source за диапазоном 0–15, дубликаты, зарезервированное значение polarity/trigger и ненулевые зарезервированные флаги. При недействительной MADT очищаются APIC bases и таблица overrides, чтобы частичный разбор нельзя было принять за готовую конфигурацию.
- Таблица остаётся в доверенной области UEFI image как boot metadata для следующего этапа; маршрутизатор пока её не использует. Её запись кодируется: bit 63 — presence, bits 32–47 — flags, bits 0–31 — GSI.
- В boot log выводятся распознанные ISA mappings. Сама маршрутизация IOAPIC не включалась; PIC/PIT остаются активными.

## Проверки

| Проверка | Результат |
|---|---|
| Свежая сборка `TEMP/stage642-madt-isa-overrides` | PASS; EFI 1 940 992 байта; диск 17 825 792 байта |
| QEMU 11.1, q35/TCG, 128 МиБ, 1 CPU, профиль `рабочий-стол` | PASS; полный сценарий загрузки и рабочего стола |
| MADT overrides из QEMU/OVMF | PASS; 5 строк: IRQ 0→GSI 2/flags 0; IRQ 5, 9, 10, 11→одноимённый GSI/flags `0x000D` |
| Непрерывность системы | PASS; `MOUSE:DONE`, GUP1 exit 7301, IPC pending 0, observer issues 0, IOAPIC routes unchanged |
| `git diff --check` относительно snapshot 642 | PASS для UEFI-парсера |

Образ SHA-256: `aa9e351d0cf26f28de1118713581c9027e5cc445036c6bcee682ff7d987a715e`.  
EFI SHA-256: `531e2a0ec278e974fb6782f25f718e1814bbd33d62070074bb57c795e0e50010`.

## Граница результата

Сценарий проверяет штатную MADT QEMU/OVMF. Отдельные гостевые тесты на повреждённую длину, дубликат IRQ, source вне диапазона и зарезервированные флаги не запускались, хотя parser отвергает их до публикации результата. Никакие IOAPIC redirection entries не менялись; доставка внешних IRQ через IOAPIC не доказана. Следующий шаг должен проверить выбор контроллера по GSI range и только затем включать адресную маршрутизацию с согласованным EOI/fallback. SMP остаётся вне KERNEL 1.0.

## Файлы и учёт

| Файл | Изменение / назначение | Строк |
|---|---|---:|
| `src/boot/uefi/x86_64/uefi_entry.S` | проверка и публикация MADT ISA source overrides, очистка при ошибке, диагностический вывод | +88 / −2 |
| `docs/roadmap/KERNEL_CHECKLIST.md` | актуальное состояние IRQ-08 | обновлено |
| `docs/roadmap/KERNEL_ROADMAP.md` | результат этапа и оставшиеся границы | +2 строки |
| `CHANGELOG.md` | запись этапа | +7 строк |
| `docs/reports/control-center/IRQ-08-MADT-SOURCE-OVERRIDES-642.md` | краткий итог карточки | 3 строки |
| `docs/stages/KERNEL_STAGE_642.md` | полный отчёт этапа | 45 строк |
| `TEMP/stage642-madt-isa-overrides/artifact-inventory.md` | перечень артефактов запуска и сборки | создаётся рядом с артефактами |
| `TEMP/stage642-madt-isa-overrides/interactive-report.json` | машинный отчёт QEMU | 487 строк |

Артефакты: инвентарь (материал в рабочем архиве) (98 строк, 92 файла), QEMU report (материал в рабочем архиве) (487 строк), boot log (материал в рабочем архиве), build report (материал в рабочем архиве). Формат type-2/флаги сверены с [ACPI 6.5, раздел 5.2.12.5](https://uefi.org/specs/ACPI/6.5/05_ACPI_Software_Programming_Model.html#interrupt-source-override-structure).
