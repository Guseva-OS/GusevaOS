# Этап 992 — SAFE-09 / FS-01: старый handle после отказа записи

**Статус: ограниченный UP/QEMU PASS.** После injected ATA WRITE EIO CPL3-клиент повторил чтение с тем же файловым handle. FS-01 вернула `IPC_STALE`, не отправляя повторный запрос в BLK/ATA.

## Результат

- QEMU 11.1, q35/TCG, UP, 128 MiB; четыре CPL3-компонента в маршруте FS client → FS-01 → BLK-01 → ATA PIO.
- Гостевой маркер: `FS01_PUBLIC_WRITE_DEVICE_FAILURE_LIFECYCLE_PASS`.
- Клиент подтвердил ошибку записи, затем отправил request ID `9122`, method `2` (read), передав тот же объектный handle. Ответ: sender FS-01, status `1`, value `IPC_STALE` (`18446744073709551593`).
- FS-01 зафиксировала request ID/method/handle/sender, resolver вернул `IPC_STALE`, IPC-ответ отправлен. Том и файловый объект остались неактивны.
- QMP для raw ATA fixture с прямой инъекцией blkdebug: 7 reads / 3584 Б, 0 успешных writes, 1 failed write, 0 FLUSH. Счётчики не содержат дополнительного I/O после stale retry.
- SHA-256 fixture до/после совпал: `a7990f7a25e74754cc139dd830e6403c276b231caeebd3758470e999cc565916`.
- SHA-256 загруженного EFI образа: `f8e83c26260833339105b0e5731f683324cce39cd93f18cd714f70fd96f761df`.
- Гостевой acceptance, `qemu_acceptance.py`, `platform_check.py`, QEMU и `git diff --check` завершились PASS; `py_compile` host-инструментов прошёл.

## Что изменено

- `src/apps/fs01_клиент_запроса.gsl` — после ошибки WRITE отправляет запрос чтения старым handle и проверяет полный IPC-ответ.
- `src/services/fs01_файловая_служба.gsl` — для сценария отказа проверяет request и владельца, вызывает общий resolver и возвращает `IPC_STALE`.
- `src/kernel/core/platform_acceptance.gsl` — проверяет guest/client/service evidence и сохранение fail-closed состояния.
- `tools/host/qemu_acceptance.py`, `tools/host/platform_check.py` — требуют специализированный маркер и проверяют host evidence. Исправлено описание backend в отчёте: этот тест использует raw fixture + blkdebug без COW overlay и без reset.

## Границы проверки

Подтверждён один сценарий ATA WRITE EIO на одном CPU в QEMU. Не подтверждены автоматическая/управляемая повторная активация тома, перезапуск FS-службы после отказа, конкурентные клиенты, физический накопитель, cold power-loss и полная K8-регрессия. Поэтому SAFE-09 и FS-01 остаются открытыми.

## Резерв перед этапом

Office Git snapshot: `fe863b3295650fe65fbd7fc381e98f8b15085f79` (`office/backup/stage-snapshots`).

## Артефакты

`TEMP/stage992-fs-stale-handle/boot-report.json`, `boot.log`, `build-report.json` и EFI/QEMU build output. Тест использовал временный raw fixture ёмкостью 66581 сектор; физический пользовательский диск не подключался.
