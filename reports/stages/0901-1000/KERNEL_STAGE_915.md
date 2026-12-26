# Этап 915 — SAFE-09: последовательное чтение двух ATA-секторов

**Статус:** PASS для целевого гостевого QEMU-сценария. SAFE-09 остаётся открыт.

## Результат

Расширен CPL3 ATA PIO probe этапа 913: одна команда `READ SECTORS (0x20)` запрашивает два последовательных сектора с LBA 0. Драйвер читает по 256 слов на сектор через owner-bound port lease; между секторами проверяет DRQ, BSY и ERR с ограничением опроса. Для каждого сектора проверяются первое и последнее слово и независимая взвешенная сумма. Любой неверный статус, таймаут или содержимое оставляет ненулевой код отказа.

QEMU acceptance теперь строит два различных детерминированных сектора и сверяет фактическую статистику блочного устройства. Snapshot overlay сохранён; выполнение ATA-команд записи в тесте отсутствует.

## Проверка

- Снимок перед изменениями отправлен в Office Git: `8b837b126419e6b3a4dbbcc9dc073d9ca6b28862` (`915 — SAFE-09: bounded multi-sector ATA PIO read`).
- `python -X utf8 tools/host/build.py --platform-case ata-pio-read --out TEMP/stage915-ata-pio-two-sector` — build success; EFI SHA-256 `06921a6cef609f3dfeeabc2a1c1d53c71aa608d930bb861e2d2e4973c8870f38`; image SHA-256 `fb706bd9df5abc9e8b65aaed05ddd0a447944074ef3d3747c699a7ab2ea630a7`.
- `python -X utf8 tools/host/qemu_acceptance.py --build TEMP/stage915-ata-pio-two-sector --timeout 60` — PASS на QEMU 11.1.0, q35/TCG, UP/128 MiB.
- Гость проверил LBA 0, 2 × 512 байта; sector checksums `1292931328` и `1052283520`, первые слова `0x1234`/`0x4321`, последние `0xAA55`/`0x5AA5`.
- QEMU независимо зарегистрировал 1024 прочитанных байта, 0 write operations и 0 записанных байт; SHA-256 fixture до и после совпадает (`0e951425c03b55ea2bc490de55ba24cc46d2a447f48e690d8242461a7cc4395e`).
- Один CPL3-компонент завершился с fault=0; освобождено 22 страницы; capabilities, IPC requests, device leases и object references после завершения — 0.

## Границы

Это ещё не универсальный block request/completion ABI: LBA и count пока фиксированы в тестовом драйвере, данные проверяются потоком PIO, но не передаются блочному потребителю как буфер. Нет обнаружения ёмкости носителя, произвольных диапазонов, очереди запросов, cancel/recovery и файловой службы. Нет физической SATA-приёмки, полной K8-регрессии или crash/power-loss испытания. SAFE-09 не закрывается.
