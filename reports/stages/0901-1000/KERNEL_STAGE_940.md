# Этап 940 — SAFE-09: отказ BLK-01 при `data_bytes=U64_MAX`

**Результат: PASS для одного профиля UP/QEMU; SAFE-09 остаётся открыт.**

- Гостевой descriptor получил точное `data_bytes=18446744073709551615` (`U64_MAX`) при `sector_count=1`, ожидаемые 512 байт. CPL3-служба вернула код 7 до ATA; клиент получил FAILED/status=6/count=0.
- QEMU 11.1 q35/TCG, UEFI, 128 MiB, 1 CPU: 3 CPL3-компонента, faults=0, штатный halt; освобождено 55 страниц.
- QMP: 0 байт чтения, 0 операций/байт записи. SHA-256 фикстуры до/после совпал: `4a6104adfcb0a033a312775179b2e5d8a8d599a3c1acf4e1e6cabdfcc370594f`.
- Образ SHA-256: `63e6717c8deacdde9e90fb9d98b04c984de9fb2db302b49f6f3cd31a3fb5c6144`. Предэтапный Office snapshot: `9a771f2b4f64380a8ba19714e33bfbe92bf6d475`.
- Подробный отчёт (материал в рабочем архиве).
