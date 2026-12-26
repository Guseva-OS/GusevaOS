# Этап 986 — SAFE-09 / FS-01: публичная запись WRITE → COMMIT → read-back

**Статус: ограниченный UP/QEMU PASS.** Настоящий CPL3-клиент прошёл авторизацию file handle, отправил публичный FSW1 WRITE в независимую файловую службу, а та провела одно-секторную транзакцию через CPL3 BLK-службу и ATA PIO. После COMMIT сектор прочитан обратно и сравнен с ожидаемым содержимым. SAFE-09 остаётся открыт.

## Что подтверждено

- Сборка: `python tools/host/build.py --platform-case blk-route --blk-request-count 1 --blk-request-lba 0 --blk-fixture-sectors 66581 --blk-fs-multicluster --blk-fs-handle-matrix --blk-fs-public-write-test --blk-repeat-requests 4 --out TEMP/stage986-fs-public-write-final2` — PASS.
- QEMU: `python tools/host/qemu_acceptance.py --build TEMP/stage986-fs-public-write-final2 --timeout 45` — PASS; QEMU 11.1.0, q35/TCG, UP, 128 MiB; гостевой `KERNEL: halt`, 4 CPL3-компонента, faults=0.
- Образ SHA-256: `441265b2aaf708f7ec9a2f44b2aea20537b00de49c82fc31a1b9394151fc7e06`.
- Гость выдал `FS01_PUBLIC_WRITE_COMMIT_PASS`: владелец/handle/WRITE право проверены; FSW1 дошёл до FS, redo payload/descriptor/commit записаны, home sector обновлён, commit очищен, read-back сравнил полный сектор.
- QMP независимо зафиксировал 8 чтений / 4096 Б, 5 успешных записей / 2560 Б и 5 успешных FLUSH; failed read/write/flush = 0. 158 страниц возвращено; гостевой процесс остановился штатно.
- Хостовая QEMU-приёмка теперь ожидает счётчики именно write-профиля и сохраняет его как публичную запись, а не как read-only fixture. JSON результата: `work/stage986-final-qemu.json`.

## Границы результата

- Это одно-секторный публичный путь на disposable QEMU snapshot overlay. Он не подтверждает сохранность после выключения питания, физический накопитель или универсальную файловую систему.
- В этом прогоне не прерывались отдельные фазы redo и не выполнялся reboot-recovery; прежние readonly-denial и повреждённый redo профили не запускались в составе этого QEMU-процесса.
- Не подтверждены concurrent writers, TOCTOU за пределами текущей однопроцессорной модели, package replacement, полная K8-регрессия и завершение SAFE-09.
- Следующий укрупнённый шаг — одна acceptance-кампания с прерыванием/повторным запуском redo recovery и регрессиями отказа публичной записи; не создавать отдельную стадию на каждое поле или точку отказа.

## Затронутые исходники

- `src/services/fs01_файловая_служба.gsl` — полный 4096-байтовый BLK IPC-запрос, одно-секторная WRITE/COMMIT-транзакция и read-back.
- `src/apps/fs01_клиент_запроса.gsl` — публичный FSW1 запрос и подтверждение COMMIT.
- `tools/host/build_impl.py` — выдача write-профиля BLK службе.
- `tools/host/platform_check.py` — профильный результат filesystem probe и условие матрицы.
- `tools/host/qemu_acceptance.py` — write-profile marker и проверяемые QMP I/O счётчики.
- `src/kernel/core/platform_acceptance.gsl` — гостевая проверка полномочий, завершения транзакции и BLK-маршрута.

## Артефакты и резерв

- Сборка и отчёты: `TEMP/stage986-fs-public-write-final2/`.
- Полный JSON QEMU acceptance: `work/stage986-final-qemu.json`.
- Предэтапный Office Git snapshot: `77a0b6e2ca3b2a0f1740efa5ae63de9e4ea03c94`.
