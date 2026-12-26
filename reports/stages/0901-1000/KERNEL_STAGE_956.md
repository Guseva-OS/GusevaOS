# Этап 956 — SAFE-09 / FS-01: групповая проверка отказов повреждённых FAT-ссылок

**Результат:** PASS для одной целевой UP/QEMU-приёмки. В том же маршруте сохранилось штатное чтение валидного файла.

## Реализация

- Fixture содержит четыре независимо повреждённые ссылки в уже загруженном FAT-секторе: свободную (`8 → 0`), bad-cluster (`9 → 0x0FFFFFF7`), reserved (`10 → 0x0FFFFFF0`) и цикл (`11 → 12 → 11`).
- CPL3-функция bounded-chain вызывается для всех четырёх случаев и должна вернуть отказ; случай, принятый как допустимая цепочка, устанавливает ошибку и не даёт этапу пройти.
- После отказной матрицы та же гостевая операция проверяет запись файла и валидную динамическую цепочку `5 → 6 → EOC`, затем читает два сектора. Число IPC обменов не увеличивалось.

## Приёмка

Команды:

```powershell
python tools/host/build.py --out TEMP/stage956-fat32-chain-matrix --platform-case blk-route --blk-fixture-sectors 66581 --blk-request-lba 0 --blk-request-count 1 --blk-repeat-requests 4 --blk-fs-multicluster
python tools/host/qemu_acceptance.py --build TEMP/stage956-fat32-chain-matrix --timeout 90
```

- QEMU 11.1, q35/TCG, 128 МиБ, 1 CPU: `PASS`; CPL3 client → CPL3 BLK service → CPL3 ATA driver.
- Гость выдал `FAT32_CHAIN_MATRIX_PASS`; затем подтвердил файл `HELLO.TXT` и валидную цепочку `5 → 6 → EOC`.
- 4 IPC обмена; QMP: 5 чтений / 2560 Б, failed reads=0, writes=0; fixture SHA-256 до/после совпал: `f4954ddfaf606594a0293d0fa4a0bd188cd67c534dd9e0e1b5347d51c7e2c50a`.
- 3 компонента, 79 страниц возвращено, `faults=0`; EFI SHA-256: `5966db7ec15e35bfa47e0de98076fe0246c1fc5cf34e3897e562d0fc6bb243df`.

## Границы

Это целевая матрица четырёх ссылок в FAT-секторе, а не исчерпывающий тест FAT32. Она не доказывает проверку всех повреждённых BPB/каталожных полей, томов с несколькими FAT-секторами, фрагментированных цепей, произвольных размеров/файлов, записи/FLUSH, восстановления, физического накопителя или полной K8-регрессии. SAFE-09/FS-01 остаются открытыми.

## Файлы и резерв

После подсчёта итоговых строк и diff относительно snapshot смотрите отчёт Control Center (материал в рабочем архиве). QEMU artefacts находятся в `TEMP/stage956-fat32-chain-matrix/`; предэтапный Office Git snapshot `5c552002cac6616d28789bd0ed2e5b4ea806891e` (`backup/stage-snapshots`). Образ и журнал не включались в Git резерв.
