# Этап 631 — IRQ-08: поиск и проверка ACPI RSDP через UEFI

**Результат: PASS для поиска и checksum-проверки RSDP в QEMU. IRQ-08 остаётся открытым.**

## Предэтапный резерв

Office Git snapshot: `71656f56a4f9701ec2c37d753d8adc96e3efb06c`, ветка `backup/stage-snapshots`.

## Реализация

До завершения UEFI bridge сохраняет число записей и адрес ConfigurationTable. Он ищет GUID ACPI 2.0 и ACPI 1.0, проверяет сигнатуру `RSD PTR ` и базовую checksum первых 20 байтов. Для RSDP revision 2+ дополнительно проверяются длина 36..4096 и extended checksum по указанной длине. Недостающая или неверная таблица только диагностируется: текущий однопроцессорный путь PIC/PIT не меняется.

Найденный указатель пока не передаётся ядру и не используется для доступа к MADT.

## Приёмка

Свежая сборка: `TEMP/stage631-acpi-rsdp-discovery`. Целевой CPU-preflight завершился PASS для standard и Secure-Boot-capable OVMF:

- `qemu64` в обоих профилях достиг `KERNEL: ready`, NXE активен, xAPIC capability обнаружена;
- UEFI ConfigurationTable содержала legacy RSDP; bridge сообщил `ACPI legacy RSDP found; checksum verified`;
- `qemu64,-nx` в каждом профиле отклонён до входа в ядро.

Политика Secure Boot не включалась. Машинные отчёты находятся в `TEMP/stage631-standard.json` и `TEMP/stage631-secure-code.json`; стандартный boot log сохранён в `TEMP/stage631-qemu-evidence/apic-present/boot.log`. SHA-256 образа: `CBDAFD9CA227145DC3DB5CA16B551E4216D78011BECAFAFA78C25D62FA303649`.

## Граница результата

Этап проверяет только наличие и целостность RSDP. Он не разбирает RSDT/XSDT или MADT, не находит LAPIC/IOAPIC, не меняет источник IRQ, не запускает IPI и не включает SMP. APIC-off QEMU-профиль по этапу 630 по-прежнему зависает до первого вывода UEFI bridge; отсутствие APIC и fallback не подтверждены. IRQ-08 остаётся открытым.

