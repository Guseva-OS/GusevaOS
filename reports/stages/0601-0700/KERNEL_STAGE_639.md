# Этап 639 — IRQ-08: локальный xAPIC для одного CPU

**Дата:** 23 ноября 2026 года  
**Карточка Control Center:** `IRQ-08-APIC-UP-639`  
**Предэтапный Office Git snapshot:** `b10d4a1219d93e0f7796b4df25a913d78152e947` (`office/backup/stage-snapshots`)  
**Итог:** частичный результат подтверждён; IRQ-08 остаётся открытым.

## Что изменено

- Kernel paging резервирует 2 МиБ по `FEE00000–FEFFFFFF`, разбивает диапазон на 4-КиБ PTE и выставляет supervisor-only, RW, NX, PCD+PWT. Образ ядра и GOP framebuffer не могут перекрыть это окно. При включённом PAT ядро требует UC-типа для выбранной записи.
- Платформенный вход переключается на уже проверенный supervisor-only kernel root до чтения MMIO. Assembly проверяет CPUID.APIC, не включает x2APIC и принимает только `IA32_APIC_BASE=FEE00000`.
- Включаются software-enable и spurious vector `0xFF` в SVR (`0x1FF`); LAPIC timer остаётся замаскирован. PIC/PIT и LINT/IOAPIC маршруты не меняются. IPI и запуск дополнительных CPU отсутствуют.
- При ошибке readback восстанавливаются старые APIC-base/SVR/LVT timer значения и выбирается продолжение по PIC/PIT.

## Проверки

| Проверка | Результат |
|---|---|
| Свежая сборка `python -X utf8 tools/host/build.py --out TEMP/stage639-irq08-up` | PASS; EFI 1,937,408 байт; disk image 17,825,792 байта |
| QEMU `q35/TCG`, 128 МиБ, 1 CPU, интерактивный `рабочий-стол` | PASS; `KERNEL: ready`, `IRQ-08: xAPIC enabled for UP; PIC/PIT timer retained`, 80 PIT-тиков, 9 компонентов |
| Доставка ввода | PASS; `MOUSE:READY`, событие передано, handoff освобождён, `MOUSE:DONE` |
| Нативный `PlatformTests.test_common_objects_and_devices` | PASS; 1/3/7/32 компонента, 1500 обменов, ownership, лимиты, stale IDs и device conflicts |
| `git diff --check` относительно предэтапного snapshot по двум изменённым исходникам | PASS |

Образ SHA-256: `0eca3225e65125d9f8570fc503d4ae76553905fdbedcae41543c2c7f85335734`.  
EFI SHA-256: `ed3a976afd9cc3b4c1ded021033ac0dff8a247b19848ab635015a864ae06b09d`.

## Граница результата

Это начальная активация только локального xAPIC на текущем CPU. Не реализованы IOAPIC redirection, переход внешних IRQ с PIC на IOAPIC, APIC timer/clocksource, IPI, AP startup, межпроцессорная синхронизация и SMP. APIC-off загрузка не проверена: ранее выбранный `qemu64,-apic` профиль зависал до входа в UEFI bridge. Поддерживается только стандартная база `FEE00000`; отличающиеся базы и x2APIC остаются безопасным неподдержанным случаем. Физическое оборудование не проверялось. Поэтому IRQ-08 не принимается целиком.

## Файлы и учёт

| Файл | Изменение / назначение | Строк |
|---|---|---:|
| `src/kernel/arch/x86_64/platform_codegen.py` | локальная активация xAPIC, проверка и rollback | 141 добавлено |
| `src/kernel/core/kernel.gsl` | UC mapping и запрет перекрытия зарезервированной области | 20 добавлено / 2 удалено |
| `docs/roadmap/KERNEL_CHECKLIST.md` | IRQ-08 отмечен как частично реализуемый | 1 добавлено / 1 удалено |
| `docs/roadmap/KERNEL_ROADMAP.md` | текущий результат и открытая граница | 2 добавлено |
| `CHANGELOG.md` | результат этапа | 8 добавлено |
| `docs/reports/control-center/IRQ-08-LAPIC-UP-639.md` | краткий отчёт карточки | 7 строк |
| `TEMP/stage639-irq08-up/artifact-inventory.md` | инвентарь 90 локальных артефактов | 98 строк |

Отчёт этапа содержит 44 строки. Полный перечень артефактов с размерами и числом строк: artifact-inventory.md (материал в рабочем архиве). QEMU-машинный результат: interactive-report.json (материал в рабочем архиве); native log: `../../TEMP/stage639-native.log`; build log: `../../TEMP/stage639-build.log`; QEMU log: `../../TEMP/stage639-qemu.log`.
