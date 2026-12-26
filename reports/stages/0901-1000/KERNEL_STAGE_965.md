# Этап 965 — SAFE-09 / FS-01: канонизация входного 8.3 имени

**Результат:** ограниченный PASS в UP/QEMU на восьми- и четырёхкластерном профилях. SAFE-09/FS-01 остаются открытыми.
**Карточка Control Center:** `SAFE-09-FS01-965` завершена; родитель `SAFE-09-905` остаётся в работе.
**Предэтапный Office snapshot:** `d39aa99c90eee68981acee29a81c12e9240faaa4` (`backup/stage-snapshots`).

## Реализация

В read-only FAT32-компонент добавлена проверка имени перед сканированием каталога. Текущий строгий профиль принимает каноническое упакованное 8.3 имя из заглавных ASCII `A-Z`, цифр, `_` и `-`; основа обязательна, пробелы допустимы только как конечный padding, расширение может быть пустым. Поиск записи вызывает тот же валидатор до чтения каталога. Добавлена одна гостевая матрица из 10 отказных входов: пустое имя, `.`/`..`, `/`, `\\`, `:`, lowercase, внутренний пробел в основе/расширении и управляющий байт. Тест использует тот же helper, что и каталоговый lookup.

## Приёмка

Восьмикластерный профиль:
`python tools/host/build.py --platform-case blk-route --platform-count 3 --blk-request-count 1 --blk-request-lba 0 --blk-fixture-sectors 66581 --blk-repeat-requests 11 --blk-fs-eight-cluster --out TEMP/stage965-name-matrix`
`python tools/host/qemu_acceptance.py --build TEMP/stage965-name-matrix --timeout 40`

Результат PASS: QEMU 11.1.0, q35/TCG, 128 MiB, 1 CPU. В `boot.log` есть `FAT32_NAME_MATRIX_PASS`, `FAT32_EIGHT_CLUSTER_PASS`, `FAT32_EIGHT_CHAIN_MATRIX_PASS` и `BLK_ROUTE_PASS`. QMP: 12 sector reads/6144 Б, failed reads=0, writes=0; fixture SHA-256 до/после `3f8885c5fcc276ebf9a07db32bed4e66eb2a2dc909092de2f809937a376603d0`.

Четырёхкластерная совместимость повторно PASS в `TEMP/stage965-four-compat`: те же маркеры матрицы имени и четырёхкластерного чтения; QMP 8 sector reads/4096 Б, failed reads=0, writes=0; fixture SHA-256 до/после `e6ccea04c35c88a2353829fa154e06e508301e25a9b56990d37c7e62f2033ec8`.

## Границы

Это проверка ASCII 8.3 входа в read-only fixture, а не полный namespace API. Не реализованы directory handles/volume binding, Unicode case-folding, LFN, вложенные каталоги, права на системные объекты, запись/commit/recovery, физический накопитель и полная K8. Матрица не закрывает пункт SAFE-09 #2 целиком и не закрывает SAFE-09.

## Файлы

- `src/services/fat32_том_только_чтение.gsl` — валидатор и единая матрица 8.3 имени.
- `src/apps/blk01_клиент_маршрута.gsl` — запуск матрицы до продолжения multicluster read path.
- `src/kernel/core/platform_acceptance.gsl` — гостевой маркер и отказ при ошибке матрицы.
- `tools/host/platform_check.py` — host oracle требует маркер.
- `docs/stages/KERNEL_STAGE_965.md`, `docs/reports/control-center/SAFE-09-FS01-NAME-MATRIX-965.md`, чек-лист, roadmap и CHANGELOG.

Артефакты: `TEMP/stage965-name-matrix/`, `TEMP/stage965-four-compat/`.
