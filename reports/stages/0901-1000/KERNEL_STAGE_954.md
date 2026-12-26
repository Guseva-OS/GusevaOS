# Этап 954 — SAFE-09 / FS-01: read-only двухкластерный файл через BLK

**Результат:** PASS для ограниченного UP/QEMU-профиля.

## Реализовано и проверено

- Корневая запись `HELLO.TXT` описывает 600-байтовый файл, начинающийся с кластера 3. CPL3-клиент проверил FAT-цепочку `3 → 4 → EOC`.
- Первый кластер и 88 байт второго кластера прочитаны одним двухсекторным BLK-запросом. Суммарно сохранились четыре IPC-сессии: BPB, FAT, каталог и файл. Квоту выдачи IPC shared-page токенов не расширяли.
- CPL3 проверил содержимое начала и границ первого/второго кластеров. QEMU/QMP: 5 ATA sector reads / 2560 байт, неудачных чтений 0, записей 0; fixture SHA-256 неизменен (`3f97907d0aa89dc653dcd1c2fe231eb7581ed35a6f5c59be3f5539809230843b`).
- 3 компонента запущены, 79 страниц возвращено, faults=0. QEMU 11.1, q35/TCG, 128 МиБ, 1 CPU. Общий результат PASS; EFI-образ SHA-256 `b1a19a40e940ad26b4e4eb902ad925ca8d4c8e0d774324e35598f70ab55cbb69`.
- Контрольный обычный 16-байтовый профиль этапа 953 повторно прошёл после изменений: 4 ATA sector reads / 2048 байт, writes=0, hash unchanged, faults=0.

## Границы

Подтверждён только фиксированный тестовый файл 600 байт с непрерывной двухкластерной цепочкой в FAT32-совместимом образе. Расчёт цепочек произвольной длины, кластеров на несколько секторов, разбросанных кластеров, переполнений/циклов/обрыва цепочки, каталога вне первого сектора, LFN, публичного IPC API, запись/FLUSH, recovery, физического накопителя и полной K8-регрессии не проверяли. SAFE-09 и FS-01 остаются открытыми.

## Изменённые файлы

- `src/services/fat32_том_только_чтение.gsl` — проверка следующего кластера, метаданных записи, содержимого второго кластера.
- `src/apps/blk01_клиент_маршрута.gsl` — проверка 600-байтового размера, цепочки и двухсекторного чтения.
- `tools/host/build_impl.py`, `tools/host/qemu_acceptance.py`, `tools/host/platform_check.py` — ограниченный профиль, fixture и независимая проверка QMP.
- `src/kernel/core/platform_acceptance.gsl`, FS-01 contract, checklist, roadmap, CHANGELOG и отчёты этапа/Control Center.

## Воспроизведение

```powershell
python tools/host/build.py --out TEMP/stage954-fat32-multicluster --platform-case blk-route --blk-fixture-sectors 66581 --blk-request-lba 0 --blk-request-count 1 --blk-repeat-requests 4 --blk-fs-multicluster
python tools/host/qemu_acceptance.py --build TEMP/stage954-fat32-multicluster --timeout 60
```

Свидетельства: `TEMP/stage954-fat32-multicluster/build-report.json`, `boot-report.json`, `boot.log`. Предэтапный Git snapshot: `77ef41c7e9c031b646d5ce720d558f4afc3ccdc2` (`backup/stage-snapshots`). Продолжать в карточке SAFE-09-FS01-950.
