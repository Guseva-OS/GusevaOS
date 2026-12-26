# Этап 938 — SAFE-09: отказ BLK-01 при нулевом `data_bytes`

**Результат: PASS для одного профиля UP/QEMU; SAFE-09 остаётся открыт.**

- Проверен descriptor `sector_count=1`, `data_bytes=0` при ожидаемых 512 байтах. Служба вернула код 7 до ATA-драйвера; клиент получил FAILED/status=6/count=0; ATA dispatch отсутствует.
- QEMU 11.1 q35/TCG, UEFI, 128 MiB, 1 CPU: 3 CPL3-компонента, faults=0, штатный halt; освобождено 55 страниц.
- QMP: 0 байт чтения, 0 операций/байт записи. SHA-256 тестовой фикстуры до/после совпал: `4a6104adfcb0a033a312775179b2e5d8a8d599a3c1acf4e1e6cabdfcc370594f`.
- Образ SHA-256: `27aab0b960c2360e9fe6bf50ef6f82cb1df6a527987beedbadef424ad1104b24`. Предэтапный Office snapshot: `b5b9b2a6501f18f9cafb60ace8d4957631dfabc7`.
- Подробный отчёт (материал в рабочем архиве).
