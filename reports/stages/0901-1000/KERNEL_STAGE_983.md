# Этап 983 — SAFE-09 / FS-01: сгруппированная матрица прав handle — PASS, ограниченный

**Результат:** один гостевой профиль проверил 11 исходов общего resolver. SAFE-09 остаётся открытым.

Предэтапный Office snapshot: `2afc58d15861f7ecf6134dfc4fbbcf2906ae2217`.

## Матрица и результат

Проверены: read-only/read разрешён; read-only/write и read-only/read|write запрещены; чужой caller запрещён; старый handle, неактивный объект и неактивный том дают `IPC_STALE`; владелец может закрыть handle без operation bit; write-only/read запрещён, write-only/write разрешён; комбинированная маска допускает комбинированную операцию. Гость сообщил `cases passed=11`.

## Приёмка

Сборка: `python tools/host/build.py --platform-case blk-route --platform-count 4 --blk-request-count 1 --blk-request-lba 0 --blk-fixture-sectors 66581 --blk-repeat-requests 4 --blk-fs-multicluster --blk-fs-handle-matrix --out TEMP/stage983-handle-rights-matrix` — PASS.

QEMU: `python tools/host/qemu_acceptance.py --build TEMP/stage983-handle-rights-matrix --timeout 40` — PASS, QEMU 11.1 q35/TCG, UP/128 MiB. Image SHA-256 `47bab962e5bfa625cc4fd8d1f6ecb131580f35f1ee23781a99fcfa76292055be`. Маркеры `FS01_HANDLE_RIGHTS_MATRIX_PASS`, `BLK_ROUTE_PASS`, `KERNEL: halt`; 4 CPL3-компонента, 100 страниц возвращено, faults=0. QMP: 6 чтений секторов/3072 Б, 0 записей и FLUSH; snapshot fixture SHA-256 `a7990f7a25e74754cc139dd830e6403c276b231caeebd3758470e999cc565916` не изменён.

## Границы

Матрица вызывает общий resolver файловой службы напрямую; это не публичный IPC write ABI и не доказательство kernel-enforced полномочий, TOCTOU-безопасности, атомарности записи, recovery или физической долговечности. `cpu_halted=true` зафиксировано при QEMU status `running`; гостевой `KERNEL: halt` присутствует. Полная SAFE-09/K8 не принята.

## Изменённые и созданные файлы

- `src/services/fs01_файловая_служба.gsl` — 555 строк; матрица из 11 вызовов общего resolver.
- `src/kernel/core/platform_acceptance.gsl` — 2843 строки; обязательный guest marker `FS01_HANDLE_RIGHTS_MATRIX_PASS`.
- `tools/host/platform_check.py` — 5970 строк; host acceptance требует marker матрицы.
- `CHANGELOG.md` — 4410 строк; `docs/roadmap/KERNEL_CHECKLIST.md` — 1087; `docs/roadmap/KERNEL_ROADMAP.md` — 279; `docs/architecture/FILE_SERVICE_CONTRACT.md` — 77.
- Созданы `docs/stages/KERNEL_STAGE_983.md` (17 строк) и `docs/reports/control-center/SAFE-09-FS01-HANDLE-RIGHTS-MATRIX-983.md` (5 строк).

Артефакты сборки и QEMU находятся в `TEMP/stage983-handle-rights-matrix/`; в резервный git snapshot они не включаются.
