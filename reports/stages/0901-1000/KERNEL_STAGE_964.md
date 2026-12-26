# Этап 964 — SAFE-09 / FS-01: чтение до восьми кластеров

**Результат:** ограниченный UP/QEMU PASS; SAFE-09/FS-01 открыты.
**Control Center:** родительская карточка `SAFE-09-905` остаётся «В работе».
**Office snapshot до этапа:** `5440ab54e365ec5ce7b4593fc8cc7c7ba5adc7d8`.

## Что сделано

Read-only маршрут CPL3 client → BLK service → ATA driver расширен для файла `HELLO.TXT` 3600 Б по фрагментированной цепочке `5 → 7 → 13 → 15 → 17 → 19 → 21 → 23 → EOC`. Добавлена/перенесена проверка матрицы повреждённых FAT-звеньев в достижимую ветку; host oracle теперь распознаёт восьмикластерный профиль и его 11 запросов. Сохранена четырёхкластерная совместимость.

При интеграции исправлены неверная граница проверки буфера, константы шаблонов хвоста, смещение FAT-ячейки в матричной мутации, недостижимый маркер, устаревшие ожидания host oracle и ограничитель IPC-цикла, из-за которого прежний короткий профиль застревал после расширения цикла.

## Проверки и результат

- Eight-cluster build: `python tools/host/build.py --platform-case blk-route --platform-count 3 --blk-request-count 1 --blk-request-lba 0 --blk-fixture-sectors 66581 --blk-repeat-requests 11 --blk-fs-eight-cluster --out TEMP/stage964-eight-cluster` — PASS.
- Eight-cluster QEMU: `python tools/host/qemu_acceptance.py --build TEMP/stage964-eight-cluster --timeout 40` — PASS, QEMU 11.1.0, q35/TCG, 128 MiB, 1 CPU; 11 client reads, QMP 12 sectors / 6144 B, failed reads=0, writes=0, 3 components, 123 pages returned, faults=0.
- Eight-cluster guest markers: BPB/read/3600-byte chain, eight-cluster malformed-chain matrix (six invalid variants rejected), root-chain/root-matrix, FAT/BPB/directory matrices and `BLK_ROUTE_PASS`.
- Fixture SHA-256 before/after: `3f8885c5fcc276ebf9a07db32bed4e66eb2a2dc909092de2f809937a376603d0`; image SHA-256 `eb97815475ad4e8ab134dfcca79b858cb59244456acb035ebf54951ee752ff58`.
- Four-cluster compatibility build with `--blk-repeat-requests 7 --blk-fs-four-cluster --out TEMP/stage964-four-compat` and `python tools/host/qemu_acceptance.py --build TEMP/stage964-four-compat --timeout 40` — PASS; 7 client reads, QMP 8 sectors / 4096 B, failed reads=0, writes=0, 3 components, 99 pages returned, faults=0.
- Four-cluster fixture SHA-256 before/after: `e6ccea04c35c88a2353829fa154e06e508301e25a9b56990d37c7e62f2033ec8`; image SHA-256 `ccf2a17e10e0be6953a54c5ff905c874c43c5de10293bb589e95bc00548ea5f3`.

## Изменённые файлы

Добавить проверенные количества строк после финальной синхронизации: `src/apps/blk01_клиент_маршрута.gsl`, `src/kernel/core/platform_acceptance.gsl`, `tools/host/platform_check.py`, `docs/stages/KERNEL_STAGE_964.md`, `docs/reports/control-center/SAFE-09-FS01-EIGHT-CLUSTER-964.md`, `docs/roadmap/KERNEL_CHECKLIST.md`, `docs/roadmap/KERNEL_ROADMAP.md`, `docs/architecture/FILE_SERVICE_CONTRACT.md`, `CHANGELOG.md`.

## Ограничения

Только bounded read-only FAT32-compatible fixture и UP/QEMU. Не доказаны произвольные FAT32, LFN, каталоги, запись/FLUSH, recovery, power-loss, физический носитель и полная K8. Этап 964 не закрывает SAFE-09.

**Артефакты:** `TEMP/stage964-eight-cluster/`, `TEMP/stage964-four-compat/` (build outputs, `boot-report.json`, QMP evidence и `boot.log`).
