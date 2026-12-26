# Этап 935 — SAFE-09: отказ BLK-01 при неверном `data_bytes`

**PASS для одного профиля UP/QEMU; SAFE-09 не закрыт.**

- Проверен IPC payload 4032 байта с descriptor `sector_count=1`, `data_bytes=511` (ожидается 512).
- CPL3-служба вернула ошибку 7; клиент получил status=6/count=0; ATA-драйвер запрос не получил (`IPC_EMPTY`).
- QEMU 11.1.0 q35/TCG, UEFI, 128 MiB, 1 CPU; 3 компонента, faults=0, CPU halted.
- ATA read=0, write=0, fixture SHA-256 неизменен: `4a6104adfcb0a033a312775179b2e5d8a8d599a3c1acf4e1e6cabdfcc370594f`.
- Образ SHA-256: `359887f0c7d4c724daa27c01934d3a9e2a1b6d5b09813f39778eea8a3d4f6766`.
- Предэтапный Office snapshot: `580ef4f9cc2e5d916e76ae8598764d870bad1862`.
- Подробный отчёт: SAFE-09-BLK-DATA-LENGTH-935 (материал в рабочем архиве).
