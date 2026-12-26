# Этап 917 — SAFE-09: guest-проверка BLK-01 дескриптора

**Статус:** PASS для GSL-проверки структуры в CPL3/QEMU. SAFE-09 и runtime block service остаются открытыми.

## Реализация

В `src/drivers/platform_device.gsl` добавлена CPL3 GSL action `block_request_validate_v1`. Она проверяет выравнивание 64-byte дескриптора, точные magic/version/size, READ+QUEUED, ненулевой request ID, отсутствие уже завершённых секторов и reserved/error, диапазон 1–8 секторов, сложение LBA без wrap и пределах capacity, ненулевой page token и точное `sector_count × 512`.

ATA-профиль выполняет acceptance-векторы валидатора перед уже существующим двухсекторным PIO чтением:

- Приняты: 2-sector запрос и границы LBA=2047/count=1, LBA=2040/count=8.
- Отклонены: ID=0, count=0/9, за ёмкостью, wrap LBA, нулевой page token, короткий data buffer, write operation, unaligned descriptor, некорректный начальный status, ненулевой sectors_done и reserved.

## Проверка

- Предэтапный Office Git snapshot: `49543d9e04c01bcbc0e6eaf8a598bd2c0acb3a4d` (`917 — SAFE-09: guest BLK-01 descriptor validation`).
- `python -X utf8 tools/host/build.py --platform-case ata-pio-read --out TEMP/stage917-blk-request-validation` — build success; EFI SHA-256 `c7063ec39b6c3fb52b401dd9220ca60c5bd785a896bd8ebd41c69d7be10ea1d4`; образ SHA-256 `1b7bfe9c2767e10b8564c9ad3eaef2446423be84bf75f564c3ef7ed50abd9136`.
- `python -X utf8 tools/host/qemu_acceptance.py --build TEMP/stage917-blk-request-validation --timeout 60` — PASS, QEMU 11.1.0 q35/TCG, UP/128 MiB. Guest прошёл все `device_check`-векторы и завершил PIO probe штатно.
- Фоновая PIO приёмка всё ещё подтвердила 1024 B read, 0 write ops/bytes, неизменный fixture SHA-256; faults=0, освобождено 22 страницы, остаточные capabilities/requests/device leases/object references=0.

## Границы

Валидатор пока вызывается тестовым CPL3-драйвером; это не отдельный блоковый сервис и не kernel-enforced ABI. Он проверяет ненулевое значение page token, но не прикрепляет его через syscall 78 и не доказывает права/владельца/поколение отображения. Нет межкомпонентного IPC request/completion, реального копирования результата в разделяемую страницу, дубликатов live request ID, cancel, busy-очереди, выхода владельца и device error/timeout acceptance. LBA/count в фактической ATA команде всё ещё фиксированы на LBA0/count2. SAFE-09 не закрывается.
