# Этап 957 — SAFE-09 / FS-01: групповая матрица BPB и записей каталога

**Результат:** PASS в целевом UP/QEMU маршруте; последующий штатный файловый путь завершился успешно.

## Проверки в CPL3

После BLK чтения валидного BPB CPL3 проверил восемь независимых повреждений на собственной копии страницы: bytes/sector, sectors/cluster, reserved sectors, число FAT, total sectors за ёмкостью устройства, нулевой FAT size, недопустимый root cluster и boot signature. Перед каждой проверкой изменялось одно поле; исходный qword восстанавливался сразу после вызова BPB-парсера.

На прочитанной копии root directory проверены семь случаев: volume attribute, directory attribute, LFN attribute, duplicate 8.3 name, нулевой первый cluster, нулевой размер и размер 1025 Б сверх лимита. После каждого мутационного сценария исходные qword восстановлены. Затем тот же маршрут проверил реальный fixture: запись `HELLO.TXT`, metadata и цепочку `5 → 6 → EOC`.

## Приёмка

```powershell
python tools/host/build.py --out TEMP/stage957-fat32-corruption-matrix --platform-case blk-route --blk-fixture-sectors 66581 --blk-request-lba 0 --blk-request-count 1 --blk-repeat-requests 4 --blk-fs-multicluster
python tools/host/qemu_acceptance.py --build TEMP/stage957-fat32-corruption-matrix --timeout 90
```

- QEMU 11.1, q35/TCG, 128 МиБ, 1 CPU: `PASS`; 4 IPC-обмена через CPL3 client → BLK service → ATA driver.
- UART подтвердил `FAT32_BPB_MATRIX_PASS`, `FAT32_DIRECTORY_MATRIX_PASS`, прежнюю FAT-chain matrix и валидный двухкластерный файл.
- QMP: 5 reads / 2560 Б, failed reads=0, writes=0; fixture SHA-256 unchanged `f4954ddfaf606594a0293d0fa4a0bd188cd67c534dd9e0e1b5347d51c7e2c50a`.
- 3 компонента, 80 страниц возвращено, `faults=0`; EFI SHA-256 `8502ca397391335d31dedebabb50e36b7b65feff669ea2b0db8e56c3bbfdeb81`.
- Однокластерный recheck на свежем коде: QEMU `PASS`, 4 reads / 2048 Б, writes=0, 3 компонента, 80 страниц возвращено, `faults=0`.

## Границы

Матрицы исполнялись в CPL3 над копиями прочитанных страниц, которые затем восстановлены; исходный диск не подвергался искусственному повреждению и остался без записей. Это проверяет отказы parser/validator, но не поведение на физических повреждённых секторах, power loss или corrupted-media recovery. Поддержка остаётся ограниченной одним корневым сектором, 8.3 и 1–2 последовательными кластерами до 1024 Б. SAFE-09/FS-01 не закрыты.

## Резерв и файлы

Предэтапный Office snapshot: `fb828efa56fe1037b7d058197d129a489d65ad25` (`backup/stage-snapshots`). Изменённые файлы, строки и размеры диагностических артефактов перечислены в отчёте Control Center (материал в рабочем архиве). QEMU outputs находятся в `TEMP/stage957-fat32-corruption-matrix/` и `TEMP/stage957-singlecluster-recheck/`.
