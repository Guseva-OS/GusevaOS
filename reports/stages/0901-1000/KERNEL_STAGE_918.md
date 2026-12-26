# Этап 918 — SAFE-09: исполнение LBA/count из BLK-01 descriptor

**Статус:** PASS для гостевого read-only ATA PIO запроса, выбранного через валидированный CPL3 дескриптор. SAFE-09 остаётся открыт.

## Что изменено

- `src/drivers/platform_device.gsl`: `ata_pio_readonly` получает стартовый LBA и число секторов аргументами; формирует LBA28-регистры `0x1F2–0x1F6` из этих значений и выполняет только ATA `READ SECTORS (0x20)`. Для LBA 0 известные тестовые секторы сверяются с контрольными словами и checksum.
- В guest acceptance профиль заново проверяет дескриптор перед I/O, выбирает LBA 2/count 1, проверяет, что команда читает именно выбранный сектор. Статусы завершения и ошибки в BLK descriptor не публикуются: payload ещё не передаётся вызывающему компоненту.
- `tools/host/qemu_acceptance.py`: тестовый носитель содержит отдельный контрольный сектор LBA 2. Host acceptance требует ровно 512 B чтения, ноль записей и неизменный хэш фикстуры.

## Проверка

- Предэтапный Office snapshot: `3e3c19a97747ee6336bf97b53e1de7f9d993106f`. Краткая метка snapshot была записана до уточнения реализации и ошибочно упоминала IPC service; этот этап фактически проверяет только выполнение LBA/count ATA-команды по descriptor.
- Сборка: `python -X utf8 tools/host/build.py --platform-case ata-pio-read --out TEMP/stage918-blk-request-lba-final` — PASS. EFI SHA-256 `beeb7f412afa184a95d0c97dfcd69c44adac6fe5113cff3ba43485f647ba23e1`; image SHA-256 `e73c44bd6fc5ca7cb10869b48ae1bdc9f9bab53e426176d1cab2b3148bc84d72`.
- QEMU: `python -X utf8 tools/host/qemu_acceptance.py --build TEMP/stage918-blk-request-lba-final --timeout 60` — PASS, QEMU 11.1.0, q35/TCG, UP/128 MiB.
- Гость выдал `ATA_PIO_READ_PASS`; запросил LBA 2/count 1; QMP подтвердил 512 B read, 0 write operations/bytes, одинаковый fixture SHA-256 до/после `ba4eac7918bf283a81778566c083364bc925c50da476d263d8eab126aaa02817`. Проверены контрольные слова `0x1357`/`0x5A5A` и checksum `998003840`.
- Lifecycle: один CPL3-компонент завершился с faults=0; возвращено 22 страницы; live capabilities, requests, device leases и object references — 0.

## Границы результата

Это исполняемый guest read-only запрос с параметрами из валидированного дескриптора, но пока один acceptance-компонент. Данные не копируются в отдельную shared data page. Это не IPC request/completion между приложением, block-службой и драйвером; page token `42` проверяется только как ненулевое поле и не подключается syscall 78; отдельной очереди запросов, cancel, дубликатов, owner-exit и device timeout/error сценариев нет. Также не подтверждены реальные SATA-устройства, DMA, файловая система и полная K8-регрессия. SAFE-09 не закрывается.
