# Этап 989 — SAFE-09 / BLK-01: групповая матрица fail-closed redo COMMIT

**Статус: PASS (ограниченная UP/QEMU-приёмка).** Одна кампания проверила пять повреждений журнала после QMP `system_reset`: checksum, magic, generation, home LBA и ненулевой tail. Все пять гостевых профилей отвергли COMMIT fail-closed: status/reply=6, count=0, expected error=32.

## Кампания

`python tools/host/redo_corruption_campaign.py --out TEMP/stage989-redo-matrix --timeout 90`

Сводка `TEMP/stage989-redo-matrix/campaign-report.json`: `all_pass=true`; все пять build и QEMU exit codes равны 0. Для каждого профиля:

- QEMU 11.1 q35/TCG, UP/128 MiB, один reset; marker `BLK-01 expected=32`.
- QMP: 2 reads / 1024 Б; 3 writes / 1536 Б и 3 FLUSH — только подготовка повреждённого COMMIT до reset; failed reads/writes/FLUSH=0.
- Snapshot fixture SHA-256 не изменился: `4a6104adfcb0a033a312775179b2e5d8a8d599a3c1acf4e1e6cabdfcc370594f`.
- Первый boot: 4 компонента, 104 страницы возвращены, faults=0.
- По второму boot QEMU сообщил `cpu_halted=true`, но `qemu_status=running`; UART не содержит обычного маркера `KERNEL: halt`. Приёмка подтверждает ожидаемый отказ и отсутствие дополнительного I/O; штатное завершение второго boot не заявляется.

## Поправка host acceptance

Первый запуск кампании выявил, что требование двух обычных `KERNEL: halt` ошибочно применяется к отрицательным сценариям. Ожидание двух halt оставлено только для успешной публичной FS recovery; отрицательный redo-профиль принимается по своему маркеру ошибки. После этой правки вся матрица прошла.

## Snapshot и отчёты

- Предэтапный Office Git snapshot: `6e33413d358a379a7b53e0ae8cd85a0eb9ba7c43` (`office/backup/stage-snapshots`).
- Stage report: `docs/stages/KERNEL_STAGE_989.md`.
- Control Center report: `docs/reports/control-center/SAFE-09-BLK-REDO-CORRUPTION-MATRIX-989.md`.
- Артефакты и полный JSON: `TEMP/stage989-redo-matrix/`.

## Границы

Это низкоуровневая проверка BLK-01 redo COMMIT, не повторная проверка публичного FS-01 IPC/write ABI. Проверены пять разновидностей повреждения после тёплого QMP reset в snapshot overlay; внезапная потеря питания, физический накопитель, конкурентные записи, универсальные файловые операции, package replacement, TOCTOU и полная K8 не проверялись. SAFE-09 остаётся открыт.
