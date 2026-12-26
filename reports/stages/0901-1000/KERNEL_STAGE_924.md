# Этап 924 — SAFE-09: полный 4-KiB data page для BLK-01

**Статус:** PASS для одного фиксированного восьмисекторного запроса LBA 2/count 8 через три независимых CPL3-компонента. SAFE-09 остаётся открытым.

## Результат

- Устранено несоответствие IPC: клиент передаёт descriptor в request payload; служба пересылает драйверу его 32-байтовый запрос с `system_call(6, ..., 96)`; драйвер извлекает payload по билету через `system_call(55, ..., 32)`.
- Результат операции возвращается через IPC reply value: старшие 32 бита — статус, младшие 32 бита — число секторов. Отдельная shared data page содержит только дисковые данные, без 64-байтового служебного заголовка.
- Удалены диагностические обходы: принудительное обнуление ошибки клиента/службы и отдельная перезапись последнего qword после ATA-цикла. Проверка последнего слова теперь проходит по штатным данным, записанным ATA read loop.
- Контракт BLK-01 обновлён по фактической структуре прототипа; это не объявляет его системным ABI.

## Проверка

- Предэтапный Office Git snapshot: `94fc77b4b631f06fc308a5f1882d8f1a02ea946f`.
- Сборка `python -X utf8 tools/host/build.py --platform-case blk-route --out TEMP/stage924-blk-full-page` — PASS; build status `success`; image SHA-256 `4166c275b6c86e1a341618cf5f1136ad8edca97c728a1bd1700e80ea5cbcb5cf`.
- QEMU `python -X utf8 tools/host/qemu_acceptance.py --build TEMP/stage924-blk-full-page --timeout 60` — PASS, QEMU 11.1.0, q35/TCG, 128 MiB, один CPU; `BLK_ROUTE_PASS`.
- Гость проверил все восемь секторов: weighted checksums `998003840, 1106054656, 0, 0, 0, 0, 0, 1171714176`; проверки границ данных подтвердили first/last words для секторов 1, 2 и 8.
- QMP: 4096 B чтения, 0 write operations и 0 write bytes; fixture SHA-256 до/после одинаков `47b5e9b18ef956aca8811b74c1b43faab19f3b18a5ec757c06074777b1478da4`.
- Три компонента, faults=0, освобождено 57 страниц; остаточные capabilities, IPC requests, device leases и object references — по 0.

## Границы

Это один фиксированный запрос, а не проверка полного набора LBA/count 1..8, переполнений и всех прав буфера в сквозном маршруте. Cancel, timeout, ошибки устройства, выход владельца, физический накопитель и файловая система не принимались. Проверка выполнялась в UP/QEMU-профиле; полная K8 и физическое оборудование не заявляются. SAFE-09 остаётся незакрытым.

## Файлы и артефакты

- Созданы: `docs/stages/KERNEL_STAGE_924.md` (21 строка), `docs/reports/control-center/SAFE-09-BLK-PAGE-924.md` (5 строк).
- Изменены относительно pre-stage snapshot: клиент GSL +17/−13 строк; block-служба +16/−18; platform driver +25/−14; `BLOCK_DEVICE_CONTRACT.md` +8/−13; roadmap +3/−1; checklist +2/−0; `CHANGELOG.md` +6/−0.
- QEMU build-каталог `TEMP/stage924-blk-full-page`: 104 файла, 43 019 992 байта. Ключевые отчёты: `build-report.json` 245 строк/30 057 B, `platform-report.json` 40 строк/792 B, `boot-report.json` и QEMU acceptance output по 692 строки/36 798 B, `boot.log` 332 строки/14 129 B.
- Консольные логи сохранены: `work/stage924-build-ipc-fix.log` (245 строк/30 302 B) и `work/stage924-qemu-ipc-fix.log` (692 строки/36 798 B). Временные диагностики также остаются в `work/stage924-*`.
