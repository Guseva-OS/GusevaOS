# Этап 936 — SAFE-09: чтение до точной границы ёмкости BLK-01

**Результат: PASS для одного профиля UP/QEMU; SAFE-09 остаётся открыт.**

- CPL3-клиент запросил LBA=2046/count=2 на тестовом устройстве ёмкостью 2048 секторов; диапазон завершился ровно на end-exclusive границе 2048.
- Маршрут client → block service → read-only ATA driver завершён; клиент проверил граничные слова обоих секторов, включая уникальный маркер последнего сектора.
- QEMU 11.1.0 q35/TCG, UEFI, 128 MiB, 1 CPU: 3/3 компонента, faults=0, штатный halt.
- QMP: прочитано 1024 байта, write operations=0, write bytes=0. SHA-256 fixture до/после совпал: `4a6104adfcb0a033a312775179b2e5d8a8d599a3c1acf4e1e6cabdfcc370594f`.
- Образ SHA-256: `8f2a22cb58ced2f3e51523b5e4f754d4c5400e5253b4918a77a0eda6a631e598`.
- Предэтапный Office snapshot: `d621f7896fce7ddde757003cff21ae22f15adb2f`.
- Подробный отчёт: SAFE-09-BLK-END-BOUNDARY-936 (материал в рабочем архиве).
