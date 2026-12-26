# Этап 1006 — SAFE-09 / FS-01: вложенный путь и сгруппированная проверка

**Статус:** PASS в ограниченном UP/QEMU профиле. SAFE-09 остаётся открыт.

## Цель

Проверить реальный путь `OPEN(DOCS/HELLO.TXT) → READ` через отдельные CPL3-компоненты и сгруппированную валидацию пути и метаданных каталога.

## Реализация

- FS-01 находит каталог `DOCS` в корневом каталоге FAT32, проверяет его ограниченную цепочку и читает запись `HELLO.TXT` из дочернего каталога.
- Проверяется цепочка файла `5 → 6 → EOC`; чтение следующего кластера определяется длиной файла, включая FAT32 с одним сектором на кластер.
- Сохранён маршрут `CPL3 file client → CPL3 file service → CPL3 block service → CPL3 ATA driver`.
- Host acceptance принимает профиль вложенного пути отдельно от legacy root-file профиля и требует маркеры успешного чтения и групповых проверок.

## Приёмка

- Снимок перед этапом в Office Git: `52ea193fb0ba33a1d5ce64fb7d3dbcfbcaac8ebf` (`backup/stage-snapshots`); подтверждение — `work/stage1006-office-prebackup.log`.
- Сборка `TEMP/stage1006-nested-path`: `build_status=success`, `blk_fs_nested_path_test=true`, `blk_fs_multicluster=true`; загруженный образ 4,829,184 байта.
- QEMU 11.1.0, q35/TCG, UEFI, 128 MiB, один CPU: exit code 0, `result=PASS`, `cpu_halted=true`.
- Гость выдал `FS01_NESTED_PATH_READ_PASS`, `FAT32_DIRECTORY_MATRIX_PASS`, `FAT32_NAME_MATRIX_PASS` и итоговый `BLK_ROUTE_PASS`.
- Host/QEMU отчёт: 4 CPL3-компонента, 162 освобождённые страницы, `faults=0`; 12 QMP чтений секторов / 6144 байта, 0 ошибок чтения, 0 записей и 0 FLUSH.
- SHA-256 образа: `f7a636922871c7330f9d7e3e2ffbc84d7a491a0fb0b8314bb26e85d7cfbe7d5d`.
- SHA-256 fixture до/после совпал: `e0bfa87928eef9380a8eb2b66561d0f0cbdfedb38bcba4a47a4797ccc62da248`.

## Границы результата

Это подтверждает один вложенный путь и его ограниченные проверки в QEMU на одном CPU. Это не подтверждает произвольную глубину каталогов, конкурентные изменения диска/TOCTOU, физический накопитель, полную K8-регрессию или завершение SAFE-09. Проверка записи и восстановления остаётся отдельной областью уже принятых этапов и не расширяется этим результатом.

## Артефакты

- Сборка и QEMU: `TEMP/stage1006-nested-path/`.
- Повторная приёмка с exit code: `TEMP/stage1006-final-qemu.log`.
- Предэтапный снимок: `work/stage1006-office-prebackup.log`.
