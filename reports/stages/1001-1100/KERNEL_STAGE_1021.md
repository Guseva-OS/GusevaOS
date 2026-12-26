# Этап 1021 — SAFE-09 / FS-01: матрица lifecycle kernel file-capability

**Результат: ограниченный UP/QEMU PASS; этап принят в указанном объёме. Карточка SAFE-09-905 и SAFE-09 остаются «В работе».**

## Что проверено

- Выдача file-object capability привязана к фактическому отправителю живого IPC ticket.
- Враждебная попытка от другого CPL3-компонента получает `IPC_STALE`.
- Повторное использование слота создаёт новое поколение capability; прежний handle остаётся `IPC_STALE`.
- После завершения владельца component slot очищен и поколение увеличено; все его object capabilities отозваны.
- Сохранённый owner ID берётся в ядре из ticket sender в момент выдачи; host acceptance сверяет таблицу поколений по component registry.

## Приёмка

- Сборка: `python tools/host/build.py --out TEMP/stage1021-cap-lifecycle-accepted --platform-case blk-route --platform-count 4 --blk-request-count 1 --blk-request-lba 0 --blk-fixture-sectors 66581 --blk-repeat-requests 4 --blk-fs-multicluster --blk-fs-kernel-cap-matrix --blk-fs-open-path-test` — PASS.
- QEMU: `python tools/host/qemu_acceptance.py --build TEMP/stage1021-cap-lifecycle-accepted --timeout 90` — PASS; QEMU 11.1.0, q35/TCG, UEFI, UP, 128 MiB, штатный halt.
- Гостевой маркер: `FS01_KERNEL_CAP_LIFECYCLE_PASS: foreign=IPC_STALE slot_reused=1 stale=IPC_STALE owner_exit=cleared`; owner ID `65537`.
- 4 CPL3-компонента, 157 страниц возвращено, `faults=0`. QMP: 11 чтений / 5632 Б, 0 записей, 0 FLUSH; исходная fixture SHA-256 неизменна: `7e5aa509865198a5b41412ef790bf732027452c07f5c413a357f56be42dedccc`.
- EFI SHA-256 `6923843a200630c411255d4bd5cc9c13d06522017d00cf401587fe6fd159989a`; build image SHA-256 `a09ca1c8a1bb40a7d9f1bd185670621f3d89937c918624e620fe626dcbb6a7c8`.

## Исправления, нужные для достоверной проверки

- Разнесены снимок IPC-очереди SAFE-09 и адреса указателей BLK-компонентов, которые ранее использовали одни и те же ячейки kernel state.
- Владелец capability больше не считывается из поля данных FS-01, где находилась строка `ACCESS`; он фиксируется из ticket sender.
- Поколение и статус компонента читаются из component registry, а не из kernel state.
- Host acceptance больше не требует маркеры legacy handle-rights/public-WRITE профилей от kernel-cap сценария; эти независимые проверки остаются отдельными профилями.

## Границы

Это один owner/foreign-sender/slot-reuse/owner-exit профиль на UP/QEMU. Этап не закрывает FS-01 целиком, SAFE-09-905, физический накопитель, power-loss, SMP или полную K8-регрессию.

## Артефакты и резерв

Сборка, UART trace и QEMU acceptance: `TEMP/stage1021-cap-lifecycle-accepted/` (материал в рабочем архиве), `TEMP/stage1021-cap-lifecycle-accepted-qemu.log` (материал в рабочем архиве). Предэтапный Office Git snapshot: `a118dc52c13b2d9cb4865796fa55a94b8c9a17de`.