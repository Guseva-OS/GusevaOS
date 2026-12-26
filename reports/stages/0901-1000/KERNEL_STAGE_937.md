# Этап 937 — SAFE-09: отказ BLK-01 при завышенном `data_bytes`

**Результат: PASS для одного профиля UP/QEMU; SAFE-09 остаётся открыт.**

- Проверен descriptor `sector_count=1`, `data_bytes=513` вместо 512 при корректном IPC payload.
- CPL3-служба вернула код 7 до ATA-драйвера; клиент получил status=6/count=0, драйвер отметил `IPC_EMPTY`.
- QEMU 11.1.0 q35/TCG, UEFI, 128 MiB, 1 CPU: 3/3 CPL3-компонента, faults=0, штатный halt; освобождено 55 страниц.
- QMP ATA read=0, write operations=0/write bytes=0. SHA-256 fixture до/после совпал: `4a6104adfcb0a033a312775179b2e5d8a8d599a3c1acf4e1e6cabdfcc370594f`.
- Образ SHA-256: `996a9ead7045fd0d6b309acf1583ce9e0a7b8e38797f67e50d1898107c6c0d45`.
- Предэтапный Office snapshot: `637a0aa06f91f3a96edda41ce155ea9957c18256`.
- Подробный отчёт: SAFE-09-BLK-DATA-BYTES-OVER-937 (материал в рабочем архиве).
