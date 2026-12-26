# Этап 913 — SAFE-09: read-only ATA PIO LBA0

**Статус:** PASS, узкая гостевая QEMU-проверка. SAFE-09 остаётся открытым.

## Что реализовано

- Добавлен отдельный однокомпонентный профиль `--platform-case ata-pio-read` (режим 78), не совмещённый с профилем IPC/ожиданий.
- CPL3-драйвер получает отдельные owner-bound port leases на ATA task-file `0x1F0–0x1F7`, control `0x3F6` и debugcon. Ядро теперь корректно классифицирует тестовый компонент как device driver и выдаёт ему эти полномочия.
- Драйвер отключает ATA interrupts через `nIEN`, выбирает master/LBA, отправляет только `READ SECTORS (0x20)` для LBA 0 и одного сектора, ждёт DRQ с ограничением опроса и читает 256 слов через syscall 99.
- Гостевая проверка сверяет полный диапазон значений, первое/последнее слово и взвешенную контрольную сумму; на успехе выдаётся `ATA_PIO_READ_PASS`. Любой отказ передаётся через ненулевой exit code.
- QEMU harness создаёт 1 MiB тестовый образ с детерминированным сектором и подключает его через `isa-ide` в snapshot overlay. Приёмка сверяет QMP block statistics и SHA-256 исходного fixture.

## Подтверждение

- `python tools/host/build.py --platform-case ata-pio-read --out TEMP/stage913-ata-pio-read-r6` — build success; EFI SHA-256 `aac0237156243017b9fd0bc8cc095613b2cd54627e70c3422cc575ef363e4579`; disk image SHA-256 `0871289a51e48b1ef665c09e6e1611ea71e5aa1204221014ad4a0bb626e7a962`.
- `python tools/host/qemu_acceptance.py --build TEMP/stage913-ata-pio-read-r6 --timeout 40` — PASS, QEMU 11.1.0, q35/TCG, UP/128 MiB.
- Гость подтвердил LBA 0 / 1 сектор / 512 байт, `first_word=4660`, `last_word=43605`, checksum `1292931328`. QEMU независимо учёл 512 прочитанных байт, 0 write operations и 0 записанных байт; hash fixture до/после совпал.
- `platform-report.json`: 1 компонент запущен и остановлен, faults=0, 22 страницы возвращены, после завершения capabilities, requests, device leases и object references равны нулю.
- Полный результат сохранён в `TEMP/stage913-ata-pio-read-r6/boot-report.json`; последовательность гостевого вывода — в `boot.log`.

## Границы этапа

Это первый guest ATA PIO read probe, а не универсальный block request/completion ABI, production storage service, файловая система или физическая SATA-приёмка. QEMU использует snapshot overlay; отчёт подтверждает отсутствие записей в данном сценарии, но драйвер не предоставляет общий режим безопасной записи/защиты носителя. Таймауты устройства, reset/recovery и abort/cancel контракт ещё не реализованы. Проверка только однопроцессорная и целевая, полной K8-регрессией не является.

Pre-stage Office snapshot: `614d18f06b893f8ef52d04ad0bef448c9a04646b`.
