# Этап 987 — SAFE-09 / FS-01: восстановление публичной записи после сброса

**Статус: ограниченный UP/QEMU PASS.** CPL3 file-service восстановила уже подтверждённую redo-транзакцию после QMP `system_reset`: проверила COMMIT, дескриптор и payload, записала home-сектор, очистила COMMIT и подтвердила home-sector read-back. SAFE-09 остаётся открыт.

## Что исправлено

При проверке нашли несогласованный checksum-контракт. Запись сохраняла сумму только исходного клиентского payload, а recovery сравнивала её с суммой полного 512-байтового сектора после применения изменения. Поэтому валидный redo отклонялся после перезапуска. Теперь descriptor получает checksum именно полного home-sector образа; recovery проверяет тот же диапазон.

Хостовая QEMU-приёмка обновлена под подтверждённый replay: ожидаются 18 чтений / 9216 байт вместо 17 / 8704. Дополнительное чтение — проверка восстановленного home-сектора после replay.

## Доказательства

- Сборка: `python tools/host/build.py --platform-case blk-route --blk-fixture-sectors 66581 --blk-request-count 1 --blk-request-lba 0 --blk-repeat-requests 4 --blk-fs-multicluster --blk-fs-handle-matrix --blk-fs-public-write-recovery-test --out TEMP/stage987-recovery-fix` — PASS.
- Гостевая приёмка: `python tools/host/qemu_acceptance.py --build TEMP/stage987-recovery-fix --guest-restarts 1 --timeout 90` — PASS; QEMU 11.1.0, q35/TCG, UP/128 MiB; один QMP `system_reset`; маркер `FS01_PUBLIC_WRITE_RECOVERY_PASS`.
- Образ SHA-256: `5c46e3d56a37f6a1d32d6568653bdb6fc042d6cb261ff5bb9f551fc7c14298f7`.
- 4 CPL3-компонента, 144 страницы возвращены, faults=0.
- QMP: 18 reads / 9216 Б, 5 writes / 2560 Б, 5 FLUSH; failed reads/writes/flushes = 0. Fixture SHA-256 после прогона совпал с ожидаемым.
- Полный JSON: `TEMP/stage987-recovery-fix/boot-report.json`; журналы сборки: `TEMP/stage987-recovery-fix/`.

## Границы

- Подтверждена одна одно-секторная redo-транзакция в disposable QEMU snapshot overlay и восстановление после тёплого QMP reset.
- Не подтверждены cold boot/power loss, долговечность физического накопителя, произвольные файловые операции, конкурентные писатели, полная K8-регрессия и SMP.
- Этот этап не закрывает SAFE-09 целиком; остаются иные критерии файловой изоляции, отказов, обновления пакетов и аппаратной приёмки.

## Затронутые исходники

- `src/services/fs01_файловая_служба.gsl` — checksum полного записанного сектора для записи и recovery.
- `tools/host/qemu_acceptance.py` — ожидаемые QMP счётчики успешного crash-recovery маршрута.
- `src/kernel/core/platform_acceptance.gsl` — штатная гостевая проверка replay; временные checksum-диагностики удалены.

## Резерв

Работа продолжила существующую карточку `SAFE-09-905`; отдельный новый пункт/карточка для каждого диагностического прогона не создавались. Предэтапный Office Git snapshot для этой продолженной кампании в доступном Office MCP не публиковался; ближайший подтверждённый snapshot предшествующего этапа 986: `77a0b6e2ca3b2a0f1740efa5ae63de9e4ea03c94`.
