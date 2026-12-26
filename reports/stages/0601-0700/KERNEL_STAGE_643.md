# Этап 643 — IRQ-08: проба маршрута PS/2 IRQ12 через IOAPIC

**Дата:** 23 ноября 2026 года  
**Карточка Control Center:** `IRQ-08-APIC-UP-639`  
**Предэтапный Office Git snapshot:** `1215b8ddc96ac6b446636bcd59fecc80d3430d61` (`office/backup/stage-snapshots`, локальная и удалённая ссылки совпали)  
**Итог:** частичный результат; IOAPIC IRQ12 не принят, PIC остаётся активным путём ввода.

## Что сделано

- Добавлена проверяемая 32-битная запись в GSL и привилегированная атомарная операция изменения mask-бита IOAPIC RTE. Изменение selector/window защищено от прерывания на однопроцессорной системе.
- Загрузочный код выбирает GSI для PS/2 IRQ12 из MADT override либо из GSI base, проверяет диапазон IOAPIC и готовит destination/vector 44 в замаскированном состоянии.
- Runtime получил метаданные маршрута и путь для LAPIC EOI. Пока гостевая доставка через IOAPIC не доказана, флаг активного IOAPIC-пути остаётся выключен, а mouse IRQ продолжает обслуживаться через PIC.

## Проверки и результат

| Проверка | Результат |
|---|---|
| `tests.compiler.test_state_memory` и `PlatformTests.test_common_objects_and_devices` | PASS; 3 проверки, включая GSL memory primitive и platform/device cases 1/3/7/32 |
| Свежая сборка `TEMP/stage643-irq12-ioapic` | PASS; EFI 1 945 088 байт; диск 17 825 792 байта |
| QEMU 11.1 q35/TCG, 128 МиБ, 1 CPU, полный desktop click сценарий с PIC fallback | PASS; мышь готова, Hub и терминал открываются, закрытие терминала восстанавливает сцену с 0 остаточных пикселей; 0 изолированных сбоев |
| Проба с активным IOAPIC IRQ12 | НЕ PASS: QEMU не доставил guest click по новому маршруту, окно Hub не открылось. Включение маршрута не принято; рабочий ввод возвращён на PIC |
| Полная K8-регрессия, SMP, физическое оборудование | не запускались |

Образ SHA-256: `1e60905f1891b2039ee56efd7f2c332396f4ce957f8b47ed6c1ca613727596fe`.  
EFI SHA-256: `3991c14e87a7c7daf157170803a6e30d8fb041d397023f07e5076930e953115a`.

## Оставшаяся работа IRQ-08

Нужно выяснить, почему q35 не доставляет mouse IRQ через подготовленную IOAPIC запись, затем отдельно подтвердить vector 44, device ownership/ACK, mask/unmask и согласованный PIC/LAPIC EOI. До этих проверок активным остаётся PIC/PIT путь. IRQ-08 и карта IOAPIC не закрыты; SMP не входит в KERNEL 1.0.

## Файлы и артефакты

| Файл | Роль | Строк |
|---|---|---:|
| `src/compiler/bootstrap-python/gslc.py` | эффект GSL для атомарного изменения IOAPIC mask | 853 строки всего |
| `src/compiler/bootstrap-python/memory_codegen.py` | helper для защищённой последовательности IOAPIC MMIO | 157 строк всего |
| `src/kernel/arch/x86_64/platform_codegen.py` | пробная настройка RTE и удержание маршрута в masked состоянии | 386 строк всего |
| `src/kernel/core/platform_acceptance.gsl` | чтение доверенных MADT/bridge метаданных | 1 843 строки всего |
| `src/kernel/core/platform_core.gsl` | единая маршрутизация mask/fallback по IRQ lease | 1 084 строки всего |
| `src/kernel/core/platform_runtime.gsl` | IRQ12 route metadata, PIC fallback и LAPIC EOI path | 4 466 строк всего |
| `tests/compiler/test_state_memory.py` | нативная проверка точной 32-битной записи | 225 строк всего |
| `docs/reports/control-center/IRQ-08-IOAPIC-IRQ12-643.md` | краткая история карточки | 3 строки |
| `TEMP/stage643-irq12-ioapic/interactive-report.json` | QEMU machine-readable результат | 521 строк |
| `TEMP/stage643-irq12-ioapic/boot.log` | гостевой журнал | 430 строк |
| `TEMP/stage643-irq12-ioapic/artifact-inventory.md` | перечень выходных файлов и размеров | см. файл |
| `docs/stages/KERNEL_STAGE_643.md` | этот полный отчёт | 48 строк |

Сборка и QEMU-артефакты: `TEMP/stage643-irq12-ioapic` (материал в рабочем архиве). Код и отчёт фиксируют промежуточный результат; карточка остаётся «В работе».
