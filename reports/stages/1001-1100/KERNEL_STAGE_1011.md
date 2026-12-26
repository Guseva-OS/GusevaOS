# Этап 1011 — SAFE-09 / FS-01: перезапуск службы после отказа записи

**Результат: ограниченный UP/QEMU PASS, 4/4 профиля.** Групповая кампания объединила WRITE EIO, FLUSH EIO, WRITE timeout и FLUSH timeout с отказным lifecycle и supervisor-перезапуском FS-01. Повторный `READ` после restart подтверждает IPC-обработчик и авторизацию handle: ответ несёт значение `0` и не возвращает байты файла.

## Изменения

- `tools/host/build_impl.py` разрешает failure-restart profile с ровно одной из четырёх инъекций публичной записи; смешивать профили в одной сборке нельзя.
- `tools/host/fs_public_write_lifecycle_campaign.py` получил `--restart-after-failure`: строит каждый профиль с supervisor restart, требует маркеры замены службы и проверяет 13 sector reads / 6656 Б после основного и replacement маршрутов. Сверяются также профильная fault injection, QMP-счётчики и fixture hash.
- Предэтапный Office Git snapshot: `1afb697182ecc11a16e43d37ab5020d6eb79dcbf`.

## Приёмка

- Команда: `python -X utf8 tools/host/fs_public_write_lifecycle_campaign.py --restart-after-failure --out TEMP/stage1011-fs-restart-matrix --timeout 120`.
- Build/QEMU PASS: четыре профиля, QEMU 11.1.0, q35/TCG, UEFI, UP/1 CPU, 128 MiB; все гости штатно завершились.
- Во всех профилях получены `FS01_PUBLIC_WRITE_DEVICE_FAILURE_LIFECYCLE_PASS`, `FS01_PUBLIC_WRITE_FAILURE_RESTART_PASS`, `FS01_PUBLIC_WRITE_DEVICE_FAILURE_REOPEN_PASS`; host process result PASS; QMP — 13 секторных чтений / 6656 Б. Это счётчик ATA/QMP маршрута, не доказательство передачи или сравнения пользовательского содержимого файла.
- WRITE EIO: failed WRITE=1, принятых WRITE=0, fixture hash unchanged.
- FLUSH EIO: accepted WRITE=1/512 Б, failed FLUSH=1, fixture hash изменён.
- WRITE timeout: accepted WRITE=1/512 Б, fixture hash изменён.
- FLUSH timeout: accepted WRITE=1/512 Б, FLUSH operation=1, fixture hash изменён.
- Образа: WRITE EIO `209f15b46278138a73e5ff27f483a38608fa4d13f26b3bd2045f4c84ca470b82`; FLUSH EIO `eabd39ea23e3442fe6b063744d50a960c947e7a4ab2bb89e7c140b52a1657c92`; WRITE timeout `11b0a64e816001a07268adfa264a6f19845067230816dafcee3b67019a4270be`; FLUSH timeout `5e55d66cbece6773aad51fcc945889f7e674b17d3c4074add4a86bc5c6880817`.
- Сводка: `TEMP/stage1011-fs-restart-matrix/campaign-report.json`; каждый профиль содержит build/QEMU отчёты и журналы в одноимённой подпапке.

## Границы

Этап подтверждает fail-closed состояние и lifecycle supervisor replacement после отказа, а также IPC-ответ на запрос READ с новым handle. Обработчик в этом профиле только проверяет handle и возвращает `value=0`; payload с байтами файла не передаётся и не сравнивается. Этап не подтверждает, что изменённый hash затронул home-sector файла, не проверяет чтение байтов старой/новой версии после перезапуска, redo recovery после reboot, компенсационный rollback, power-loss или физическую долговечность. При EIO/timeout операция может иметь неопределённый результат; успешный ACK и долговечность не утверждаются. SAFE-09 остаётся открыт.

## Файлы реализации

Изменены `tools/host/build_impl.py` (1 241 строка итогом) и `tools/host/fs_public_write_lifecycle_campaign.py` (215 строк итогом). Созданы `docs/stages/KERNEL_STAGE_1011.md` (31 строка) и `docs/reports/control-center/SAFE-09-FS01-RESTART-FAILURE-MATRIX-1011.md` (11 строк).

Относительно предэтапного Office snapshot `1afb697182ecc11a16e43d37ab5020d6eb79dcbf`: `build_impl.py` +6/−5 строк; campaign runner +28/−6; `KERNEL_CHECKLIST.md` +2/−1; `KERNEL_ROADMAP.md` +2/−1; `CHANGELOG.md` +7/−1; `BLOCK_DEVICE_CONTRACT.md` +3/−0; `FILE_SERVICE_CONTRACT.md` +3/−0. Поздняя формулировочная поправка уточнила, что post-restart READ подтверждает handle IPC без передачи file payload; гостевой QEMU не запускался повторно.
