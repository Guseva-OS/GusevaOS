# Этап 641 — IRQ-08: безопасная проверка окна IOAPIC в UP

**Дата:** 23 ноября 2026 года  
**Карточка Control Center:** `IRQ-08-APIC-UP-639`  
**Предэтапный Office Git snapshot:** `e22db4a661d227b597f393e33984f542107fbdd8` (`office/backup/stage-snapshots`)  
**Итог:** частичная проверка подтверждена; IRQ-08 остаётся открытым.

## Что изменено

- UEFI извлекает одну запись IOAPIC из MADT type 1 и передаёт проверенный base ядру. Невыровненный, ниже bootstrap-раздела, за пределами поддерживаемой 32-битной identity map адрес, несколько контроллеров или перекрытие защищённых областей не допускаются к использованию.
- Kernel page tables отображают 4-КиБ страницу выбранного IOAPIC как supervisor RW/NX/UC. Если IOAPIC и LAPIC попадают в один 2-МиБ блок, их PTE используют общую таблицу; соседние страницы сохраняют обычные identity flags.
- После перехода на kernel root xAPIC helper выбирает IOAPIC Version register и читает его без записи в redirection table. Неподдерживаемое значение отмечается диагностикой. PIC/PIT и маршруты внешних IRQ не меняются.

## Проверки

| Проверка | Результат |
|---|---|
| Свежая сборка `TEMP/stage641-irq08-ioapic-window-abi-final` | PASS; EFI 1 940 480 байт; диск 17 825 792 байта |
| QEMU 11.1, q35/TCG, 128 МиБ, 1 CPU, профиль `рабочий-стол` | PASS; MADT сообщил LAPIC `FEE00000`, IOAPIC `FEC00000`, GSI base 0; version register читается |
| Сохранение обычного загрузочного пути | PASS; 80 PIT-тиков, мышиное событие доставлено, `MOUSE:DONE` |
| GUP1 upload и запуск CPL3 | PASS; exit 7301, supervisor/child живы, IPC pending 0, observer issues 0 |
| `PlatformTests.test_common_objects_and_devices` | PASS; 1/3/7/32 компонента, 1500 обменов, ограничения и leases |
| `git diff --check` относительно предэтапного снимка | PASS для трёх изменённых исходников |

Образ SHA-256: `959d7fd70c390f77db5bef95c8bfb5acf13f9af2bbbf5bd4ef8c2026960d2a67`.  
EFI SHA-256: `df580ec6c991caf120ce91b6785dc5f2a21381cf632f695f4c46f5d16049d7df`.

## Граница результата

Этот этап не программирует IOAPIC redirection entries и не переводит внешние IRQ с PIC на IOAPIC. MADT interrupt source overrides ещё не передаются в маршрутизатор. APIC timer, IPI, остановка PIC, AP startup/SMP, APIC-off fallback и физическая аппаратура не проверялись. SMP не входит в KERNEL 1.0. Поэтому этап подтверждает доступность контроллера и безопасное отображение, но не доставку внешних прерываний через IOAPIC.

## Файлы и учёт

| Файл | Изменение / назначение | Строк |
|---|---|---:|
| `src/boot/uefi/x86_64/uefi_entry.S` | извлечение и передача MADT IOAPIC base, диагностика | +42 / −1 |
| `src/kernel/core/kernel.gsl` | отдельное UC отображение IOAPIC PTE, проверки границ и пересечений | +47 / −2 |
| `src/kernel/arch/x86_64/platform_codegen.py` | чтение IOAPIC Version register после включения xAPIC | +46 |
| `docs/roadmap/KERNEL_CHECKLIST.md` | состояние IRQ-08 и границы подтверждения | обновлено |
| `docs/roadmap/KERNEL_ROADMAP.md` | актуальный результат этапа | +2 строки |
| `CHANGELOG.md` | запись этапа | +7 строк |
| `docs/reports/control-center/IRQ-08-IOAPIC-MMIO-UP-641.md` | краткий итог карточки | 3 строки |
| `docs/stages/KERNEL_STAGE_641.md` | подробный отчёт этапа | 46 строк |
| `TEMP/stage641-irq08-ioapic-window-abi-final/artifact-inventory.md` | инвентарь запуска и сборки | создаётся рядом с артефактами |
| `TEMP/stage641-irq08-ioapic-window-abi-final/interactive-report.json` | машинный отчёт свежей QEMU-приёмки | 487 строк |

Артефакты: инвентарь (материал в рабочем архиве), QEMU report (материал в рабочем архиве), boot log (материал в рабочем архиве), build report (материал в рабочем архиве).
