# Этап 952 — SAFE-09 / FS-01: read-only FAT32 lookup и чтение файла через CPL3 BLK

**Результат:** PASS для ограниченного одноядерного QEMU-профиля. SAFE-09 и FS-01 остаются открытыми.

## Реализовано и подтверждено

- CPL3-клиент последовательно запросил через отдельную CPL3 BLK-службу и ATA-драйвер четыре сектора тестового тома: BPB (LBA 0), FAT (LBA 32), корневой каталог (LBA 1056) и данные файла (LBA 1057).
- CPL3-парсер принял ограниченный FAT32-совместимый BPB, проверил EOC для кластера 3, нашёл корневую запись 8.3 `HELLO.TXT` и сверил все 16 байт содержимого `GUSEVA-FS-READY!`.
- QEMU/QMP: 4 чтения / 2048 байт, неудачных чтений 0, записей 0; SHA-256 образа до/после одинаков: `0d0fb5ca27cc3a7a42b1fd762d5f35b3d66ca535ed20d4e580097ccf34da761e`.
- 3 CPL3-компонента запущены, 79 страниц возвращено, `faults=0`. QEMU 11.1, q35/TCG, 128 МиБ, 1 CPU. Результат PASS; EFI-образ SHA-256 `365bffabd5eb13cf3111cc7b2a6289f4829a8dc48a8e6a9ec0ddff9aaccc9a19`.

## Изменённые файлы

- `src/services/fat32_том_только_чтение.gsl` — ограниченная проверка BPB, цепочки FAT, записи каталога и полезной нагрузки.
- `src/apps/blk01_клиент_маршрута.gsl` — четыре последовательных чтения и проверка содержимого на стороне CPL3.
- `src/kernel/core/platform_acceptance.gsl` — гостевые маркеры успешного BPB и файлового чтения.
- `tools/host/build_impl.py`, `tools/host/qemu_acceptance.py`, `tools/host/platform_check.py` — ограниченный fixture, конфигурация и проверка QMP/маркеров.
- `docs/architecture/FILE_SERVICE_CONTRACT.md`, `docs/roadmap/KERNEL_CHECKLIST.md`, `docs/roadmap/KERNEL_ROADMAP.md`, `CHANGELOG.md` — статус и границы результата.

## Границы

Это runtime-прототип чтения одного короткого файла из фиксированного тестового образа, а не универсальная файловая система. Не реализованы обход вложенных каталогов, LFN, файлы с несколькими кластерами, запись, FLUSH, восстановление после прерванной записи, отрицательная матрица BPB/FAT, физический накопитель и полная K8-регрессия. Формат пользовательского диска Guseva OS этим этапом не утверждён.

## Воспроизведение

```powershell
python tools/host/build.py --out TEMP/stage952-fat32-read-final --platform-case blk-route --blk-fixture-sectors 66581 --blk-request-lba 0 --blk-request-count 1 --blk-repeat-requests 4
python tools/host/qemu_acceptance.py --build TEMP/stage952-fat32-read-final --timeout 60
```

Свидетельства: `TEMP/stage952-fat32-read-final/build-report.json`, `boot-report.json`, `boot.log`. Предэтапный снимок: `6221f76f2c8942a527aa534690dfe24c59b68589` (`backup/stage-snapshots`). Продолжать в существующей карточке SAFE-09-FS01-950; отдельную карточку для этапа не создавать.
