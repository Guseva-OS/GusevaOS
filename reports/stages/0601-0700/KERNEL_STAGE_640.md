# Этап 640 — IRQ-08: LAPIC base из MADT в kernel page tables

**Дата:** 23 ноября 2026 года  
**Карточка Control Center:** `IRQ-08-APIC-UP-639`  
**Предэтапный Office Git snapshot:** `862f7a007bfcc13c0aff9d551d7bdb99ec10cc91` (`office/backup/stage-snapshots`, локальная и удалённая ссылки совпали)  
**Итог:** частичный результат подтверждён; IRQ-08 остаётся открытым.

## Что изменено

- UEFI читает 32-битный LAPIC base из MADT и запись type 5 (Local APIC Address Override). Передаётся только выровненный адрес, который текущая bootstrap identity map может представить: от 2 МиБ до 4 ГиБ. Неподдерживаемое значение становится нулём; путь xAPIC тогда не обращается к MMIO, PIC/PIT остаются действующими.
- Kernel entry принимает base как отдельный аргумент. Таблица страниц разбивает нужную 2-МиБ identity-область; только 4-КиБ LAPIC-страница получает PCD+PWT/UC, остальные страницы сохраняют обычные RW/NX identity PTE. Перекрытие области образом ядра или GOP framebuffer отвергается до включения paging.
- Архитектурный код сверяет IA32_APIC_BASE с тем же проверенным значением из UEFI image и только затем читает LAPIC MMIO. Нет передачи этого параметра через служебное состояние или пользовательский компонент.

## Проверки

| Проверка | Результат |
|---|---|
| Свежая сборка в `TEMP/stage640-irq08-madt-lapic-map-final` | PASS; EFI 1 938 432 байта; диск 17 825 792 байта |
| QEMU 11.1, q35/TCG, 128 МиБ, 1 CPU, профиль `рабочий-стол` | PASS; MADT base `FEE00000`; xAPIC enabled; 80 PIT-тиков |
| Ввод и загрузка | PASS; `MOUSE:READY` → `MOUSE:DONE`; GUP1 upload/validation/launch; exit 7301 |
| Жизненный цикл пакета | PASS; supervisor и ребёнок живы; ожидающих IPC-запросов 0; observer issues 0 |
| `PlatformTests.test_common_objects_and_devices` | PASS; 1/3/7/32 компонента, 1500 обменов, лимиты/владение/устройства/IRQ |
| `git diff --check` против предэтапного snapshot | PASS для исходников и документов этапа |

Образ SHA-256: `1628f5f68d84bc91430492f3a4b58fc889d715c856f079fd1307edb02b084d4f`.  
EFI SHA-256: `62d26c9396408efa4b725d6b824f6dea9c431352262adec63fc753c64e12b7a3`.

## Граница результата

QEMU предоставил обычный MADT base `FEE00000`; запись address override type 5 и неподдерживаемые адреса обработаны кодом, но отдельный гостевой профиль с нестандартным base не запускался. Не реализованы IOAPIC redirection и маршрутизация внешних IRQ на LAPIC, APIC timer, IPI и SMP. APIC-off и физическое оборудование не проверялись. SMP не входит в KERNEL 1.0. Поэтому IRQ-08 не принимается целиком.

Первая пробная QEMU-сборка этапа сообщила `GUP1 launch failed` с кодом 799980 после добавления LAPIC base в конец `platform_state`. Запись удалена, адрес читается архитектурным кодом из UEFI global; чистая сборка и полный повторный сценарий прошли. Первопричина промежуточного отказа отдельно не доказана.

## Файлы и учёт

| Файл | Изменение / назначение | Строк |
|---|---|---:|
| `src/boot/uefi/x86_64/uefi_entry.S` | MADT LAPIC base/type-5 parse, передача kernel arg, boot diagnostic | +34 / −1 |
| `src/kernel/arch/x86_64/platform_codegen.py` | сравнение LAPIC base с MADT перед MMIO | +9 / −3 |
| `src/kernel/core/kernel.gsl` | динамическое UC отображение LAPIC base | +35 / −14 |
| `docs/roadmap/KERNEL_CHECKLIST.md` | актуальная IRQ-08 граница и ссылки | +2 / −2 |
| `docs/roadmap/KERNEL_ROADMAP.md` | запись результата Stage 640 | +2 строки |
| `CHANGELOG.md` | журнал этапа | +8 строк |
| `docs/reports/control-center/IRQ-08-MADT-LAPIC-MAP-640.md` | краткий отчёт карточки | 7 строк |
| `TEMP/stage640-irq08-madt-lapic-map-final/artifact-inventory.md` | инвентарь сборки и QEMU | 96 строк; 90 файлов описано |
| `TEMP/stage640-irq08-madt-lapic-map-final/interactive-report.json` | машинный результат полного QEMU-сценария | 490 строк |
| `TEMP/stage640-final-build.log`, `TEMP/stage640-final-qemu.log`, `TEMP/stage640-native.log` | журналы сборки, QEMU и native-проверки | создаются рядом с проектом |

Отчёт этапа: 49 строк. Артефакты собраны в `TEMP/stage640-irq08-madt-lapic-map-final`; полный список, размеры и строки — в artifact-inventory.md (материал в рабочем архиве). Машинный отчёт: interactive-report.json (материал в рабочем архиве).

