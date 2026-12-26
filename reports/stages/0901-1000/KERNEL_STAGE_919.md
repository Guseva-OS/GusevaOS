# Этап 919 — SAFE-09: BLK-01 descriptor передан службе по CPL3 IPC

**Статус:** PASS для передачи и проверки дескриптора block-запроса между двумя CPL3-компонентами через существующий IPC-06 payload. SAFE-09 остаётся открыт.

## Что изменено

- CPL3-клиент вкладывает 64-байтовый BLK-01 descriptor в начало 4032-байтового IPC payload: read, request ID 7, LBA 2, count 1, token field 42, expected bytes 512, error/reserved 0.
- CPL3-служба сначала принимает IPC-сообщение, затем получает неизменяемый payload snapshot через syscall 55 и проверяет все поля дескриптора. Оставшиеся 496 qword проверяются как прежний payload fixture; итоговая проверка охватывает все 504 qword.
- Host QEMU acceptance классифицирует `ipc-payload` как профиль с runtime allocations и проверяет bitmap живых страниц в пределах управляемых PMM-регионов.

## Проверка

- Предэтапный Office snapshot: `2d873cc4804ae8d44920f2cf4428e3650eb8dda5`.
- Сборка: `python -X utf8 tools/host/build.py --platform-case ipc-payload --out TEMP/stage919-blk-ipc-final` — PASS.
- QEMU: `python -X utf8 tools/host/qemu_acceptance.py --build TEMP/stage919-blk-ipc-final --timeout 60` — PASS, QEMU 11.1.0, q35/TCG, UP/128 MiB. Image SHA-256: `b61d92d852ac725c499dbd0021222cd53b60f1e9b84afbd63e49567128849ad3`.
- Гость подтвердил IPC-06 обмен snapshot 4032 B и полный ответ; два CPL3-компонента, faults=0. Освобождено 40 страниц; PMM: 18 837 всего, 18 833 свободно, 4 живых runtime-страницы. Live capabilities, requests, device leases и object references — 0.

## Границы результата

Это реальная передача BLK-01 descriptor от CPL3-клиента CPL3-службе через IPC snapshot с проверкой полей адресатом. Token `42` пока является только полем дескриптора: он не создан как syscall 78 shared-page capability. Служба не передаёт запрос ATA-драйверу, данные не возвращаются клиенту и descriptor не получает `COMPLETED`. Не проверены очередь/дублирование/cancel/owner-exit для block requests, физический SATA, файловая система и полная K8-регрессия. SAFE-09 не закрывается.

## Созданные отчёты

- [Отчёт этапа](../0901-1000/KERNEL_STAGE_919.md) — 25 строк.
- Краткая карточка Control Center (материал в рабочем архиве) — 3 строки.
