# Этап 632 — IRQ-08: проверка ACPI RSDT и MADT

**Результат: PASS для чтения и структурной проверки ACPI topology в QEMU. IRQ-08 остаётся открытым.**

## Предэтапный резерв

Office Git snapshot: `2cccef2d62c8cc669d55457f8f4d9db889ca91cc`, ветка `backup/stage-snapshots`.

## Реализация

После проверки RSDP UEFI bridge по legacy RSDT адресу проверяет подпись, длину (36..65536) и checksum RSDT, находит запись `APIC`, затем проверяет MADT (минимум 44 байта, максимум 65536 и checksum). Все элементы MADT проверяются по длине и границам таблицы. Считаются включённые Local APIC/x2APIC процессоры и записи IOAPIC. Результаты печатаются в hex в boot log.

Это read-only обнаружение: таблицы не передаются ядру, MMIO не отображается, APIC не включается; PIC/PIT не менялись.

## Приёмка

Свежая сборка: `TEMP/stage632-madt-validation`, SHA-256 образа `32FFDA06239E31386CFFCEAD810C0CC3EE87BB76D081963B65DC309DFFE6CE7E`.

В standard и Secure-Boot-capable OVMF профилях QEMU пробник завершился PASS. В каждом:

- обнаружен валидный legacy RSDP;
- RSDT и MADT прошли signature/checksum/length проверки;
- найдено 1 включённое процессорное APIC-запись и 1 запись IOAPIC;
- CPU `qemu64` достиг `KERNEL: ready`, `EFER=0xD00`, NXE включён;
- CPU `qemu64,-nx` отклонён до входа в ядро.

Отчёты: `TEMP/stage632-standard.json`, `TEMP/stage632-secure-code.json`; подробный boot log — `TEMP/stage632-qemu-evidence/apic-present/boot.log`.

## Граница результата

Не проверены и не реализованы отображение APIC MMIO, программирование LAPIC/IOAPIC, IRQ-маршрутизация, переход с PIC/PIT, AP startup, IPI, SMP-локи и межъядерное исполнение. Этап 630 также оставил APIC-off CPU профиль непроверенным: QEMU/OVMF не доходит до UEFI bridge при `qemu64,-apic`. Поэтому IRQ-08 остаётся открытым.

