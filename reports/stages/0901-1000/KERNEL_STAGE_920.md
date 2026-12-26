# Этап 920 — SAFE-09: реальный shared-page grant в IPC-запросе BLK-01

**Статус:** PASS для owner-issued shared-page grant между двумя CPL3-компонентами и его полного штатного отзыва/освобождения. SAFE-09 остаётся открыт.

## Реализовано

- CPL3-клиент резервирует и отображает отдельную страницу, записывает маркер `920001` и выдаёт её конкретной службе через syscall 77.
- Полученный токен записывается в 64-байтовый BLK-01 descriptor, передаваемый ранее созданным IPC-06 маршрутом.
- После аутентифицированного IPC-приёма служба подключает страницу syscall 78, читает маркер, пишет acknowledgement `920002` в ту же страницу и отсоединяет отображение syscall 80.
- Клиент читает acknowledgement, проверяет stale-токен syscall 79 после отсоединения, снимает собственное отображение syscall 36 и освобождает резерв syscall 46.
- Гостевая приёмка сверяет token, адреса обеих CPL3-карт, маркер, acknowledgement, коды detach/revoke/unmap/release. Host acceptance требует соответствующий гостевой trace и проверяет точный ledger освобождения для этого профиля.

## Проверка

- Предэтапный Office snapshot: `a2289584ca833c3fbc4a46a2b4cab3b89a9e0394` (remote `office/backup/stage-snapshots` подтверждён через `git ls-remote`).
- Сборка: `python -X utf8 tools/host/build.py --platform-case ipc-payload --out TEMP/stage920-blk-shared-page` — PASS.
- QEMU: `python -X utf8 tools/host/qemu_acceptance.py --build TEMP/stage920-blk-shared-page --timeout 60` — PASS, QEMU 11.1.0, q35/TCG, UP/128 MiB. Image SHA-256: `d9c570c061f2d9588f0ca7852f3f74b9d2c1939f7bf5e37976b3f8fd9e084e66`.
- Trace: token `1`; owner/service virtual address `34360819712` в двух отдельных адресных пространствах; маркер `920001`; acknowledgement `920002`; detach/unmap/release вернули `0`; попытка повторно отозвать уже consumed token вернула `IPC_STALE`.
- Два CPL3-компонента завершились без faults; освобождено 43 страницы, aggregate release ledger также 43, allocation deltas `[0,0]`. Live capabilities, requests, device leases и object references — 0.
- PMM runtime bitmap сверён с физической картой: 18 836 страниц всего, 18 832 свободны, 4 живые страницы, allocation failures — 0.

## Границы результата

Это проверяет полномочие общей страницы, доступ адресата, обратный обмен данными-маркером, отсоединение, отзыв и очистку. Shared page пока не содержит sector data и не передаётся ATA-драйверу; службу ещё не связали с дисковым I/O, данные/статус завершения не возвращаются клиенту через BLK-01, а cancel/timeout/device error/owner-exit для block request не покрыты. Не запускалась полная K8-регрессия; физический SATA и файловая система не подтверждены. SAFE-09 не закрывается.

## Созданные отчёты

- [Отчёт этапа](../0901-1000/KERNEL_STAGE_920.md) — 29 строк.
- Краткая карточка Control Center (материал в рабочем архиве) — 3 строки.
