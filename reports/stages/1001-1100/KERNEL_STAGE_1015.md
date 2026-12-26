# Этап 1015 — SAFE-09 / FS-01: отзыв grant у ожидающего OPEN

**Результат: ограниченный UP/QEMU PASS для queued-before-receive. SAFE-09 остаётся открыт.**

## Что проверено

Клиент отправляет OPEN в FS-01, пока служба спит на таймере. В момент отзыва полномочия ядро непосредственно подтверждает, что запись OPEN (caller — клиент, receiver — FS-01, message ID 9100) ещё находится в IPC queue и FS-01 ожидает таймер. После пробуждения служба получает OPEN; attach grant завершается `IPC_STALE`, служба выдаёт один ответ, не читает данные файла, а grant, object и page очищаются.

Это закрывает пробел этапа 1014: тогда grant отзывался уже после приёма OPEN службой. Этап 1015 доказывает конкретный порядок «запрос в очереди → revoke → receive» для одного UP/QEMU сценария.

## Приёмка

- Предэтапный Office Git snapshot: `ba847b9ea7acef42b2dbedaa2d6379b86c943e4c`.
- Сборка: `python tools/host/build.py --out TEMP/stage1015-open-queued-revoke --platform-case blk-route --blk-request-lba 0 --blk-request-count 1 --blk-fixture-sectors 66581 --blk-repeat-requests 4 --blk-fs-multicluster --blk-fs-open-revoked-grant` — SUCCESS.
- `python tools/host/qemu_acceptance.py --build TEMP/stage1015-open-queued-revoke --timeout 90` — PASS; QEMU 11.1 q35/TCG, UEFI, UP/1 CPU, 128 MiB; штатный halt.
- Гостевой маркер в `TEMP/stage1015-open-queued-revoke/boot.log`: `FS01_OPEN_REVOKED_QUEUED_PASS`.
- QEMU-образ SHA-256: `89c61dc1b996d45d510fc725b605e1eb88fc8d4175a4a6c9029c366b5abce048`.
- Артефакты: `TEMP/stage1015-open-queued-revoke/`.

## Границы результата

Это один адресный сценарий, а не закрытие всего критерия 7 или карточки SAFE-09. Он не подтверждает конкурентный TOCTOU/SMP, все варианты порядка доставки и отзыва, полную K8-регрессию, физический накопитель или power-loss. Другие критерии файловой службы также остаются открытыми.
