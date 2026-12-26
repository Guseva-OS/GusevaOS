# Этап 1014 — SAFE-09 / FS-01: отзыв grant после получения OPEN

**Результат: ограниченный UP/QEMU PASS для revoke-after-receipt. Пункт 7 SAFE-09 не закрыт.**

## Что проверено

Клиент отправляет OPEN, получает от FS подтверждение приёма, отзывает page grant до attach буфера; FS пытается attach и получает `IPC_STALE`, посылает один ответ, не читает данные файла и очищает grant/page/object. Это проверяет отказ между доставкой запроса и использованием его буфера.

## Критическая граница

Служба уже получила OPEN до отзыва grant: это подтверждает ACK. Поэтому сценарий **не проверяет** отзыв grant, пока OPEN ещё ожидает в kernel IPC queue. Guest marker намеренно назван `FS01_OPEN_REVOKED_AFTER_RECEIPT_PASS`; он не является PASS критерия 7.

## Приёмка

- Предэтапный Office Git snapshot подтверждён: `a4c357dcd18f7b8bd655d9212313668a01d7a650`.
- Сборка: `python tools/host/build.py --platform-case blk-route --platform-count 4 --blk-request-count 1 --blk-request-lba 0 --blk-fixture-sectors 66581 --blk-repeat-requests 4 --blk-fs-multicluster --blk-fs-open-revoked-grant --out TEMP/stage1014-open-revoked-grant-final` — SUCCESS.
- `python tools/host/qemu_acceptance.py --build TEMP/stage1014-open-revoked-grant-final --timeout 90` — PASS; QEMU 11.1 q35/TCG, UEFI, UP/1 CPU, 128 MiB; `cpu_halted=true`, `faults=0`.
- Гостевой маркер: `FS01_OPEN_REVOKED_AFTER_RECEIPT_PASS`.
- QMP: 6 чтений / 3072 Б (подготовка fixture), 0 записей/0 FLUSH; fixture SHA неизменён. Образ SHA-256 `3c11cbb5a5b1cfa3eb10ad02cff80ca1eef8677245fa9e305e3cb236d96fdcc8`.
- Артефакты: `TEMP/stage1014-open-revoked-grant-final/`.

## Статус SAFE-09

Этот подрезультат не закрывает ни критерий 7 целиком, ни SAFE-09. Для критерия 7 требуется детерминированно показать, что отзыв произошёл до получения OPEN службой, затем подтвердить один исход и очистку без чтения пользовательского буфера. Остальные критерии SAFE-09 также остаются открыты согласно `FILE_SERVICE_CONTRACT.md`.