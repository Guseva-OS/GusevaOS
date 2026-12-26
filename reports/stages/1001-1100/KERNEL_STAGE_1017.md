# Этап 1017 — SAFE-09 / FS-01: отмена ожидающей публичной записи

**Результат: ограниченный UP/QEMU PASS. SAFE-09 остаётся открыт.** Проверен сценарий отзыва/отмены публичного FS WRITE, уже поставленного в очередь, но ещё не принятого FS-01.

## Проверенный маршрут

- CPL3-клиент поставил публичный WRITE в очередь FS-01, затем отменил его до приёма службой.
- FS-01 вернула ровно один `IPC_CANCELLED`, закрыла объект; повтор со старым поколением завершился `IPC_STALE`.
- Гостевой маркер: `FS01_PUBLIC_WRITE_CANCEL_QUEUED_PASS`; общий маршрут: `BLK_ROUTE_PUBLIC_WRITE_CANCEL_QUEUED_PASS`.
- QMP подтвердил 6 чтений / 3072 Б, 0 записей, 0 FLUSH. Чтения относятся к загрузке/проверке FAT32 fixture; запись файла не диспетчеризована. SHA-256 fixture до/после совпал: `7e5aa509865198a5b41412ef790bf732027452c07f5c413a357f56be42dedccc`.
- Гость штатно остановился (`KERNEL: halt`): 4 CPL3-компонента, 116 возвращённых страниц, `faults=0`.

## Приёмка и пределы

- Предэтапный Office Git snapshot: `3d1b74b28760cdb4d69de776bf7e88139f623bcd`.
- Сборка и QEMU acceptance: `TEMP/stage1017-queued-cancel-accepted/`; QEMU 11.1.0, q35/TCG, UEFI, UP/1 CPU, 128 MiB.
- Образ SHA-256: `f5b1025364d83a68d71c4936620e060b5edcb92232a8c082cea3144f3ec24817`.
- Это доказывает только отмену одного queued public WRITE до приёма FS-01. Это не проверяет отмену после dispatch, запись/FLUSH во время выполнения устройства, конкурентный TOCTOU, физический носитель или полную K8-регрессию; SAFE-09 не закрыт.

## Изменённые файлы

| Файл | Назначение | Изменение от snapshot | Строк после этапа |
| --- | --- | ---: | ---: |
| `src/kernel/core/platform_acceptance.gsl` | Гостевой критерий queued WRITE cancellation и точный PASS-маркер | +8 / −1 | 3024 |
| `tools/host/platform_check.py` | Валидация cancellation-профиля и QMP/I/O ожиданий | +32 / −14 | 6208 |
| `tools/host/qemu_acceptance.py` | Маркер маршрута и семантика счётчика запроса для cancellation-профиля | +11 / −2 | 8212 |
| `docs/stages/KERNEL_STAGE_1017.md` | Отчёт этапа для архива стадий | создан | 32 |
| `docs/reports/control-center/SAFE-09-FS01-QUEUED-WRITE-CANCEL-1017.md` | Доказательства для истории карточки SAFE-09 | создан | 29 |
| `docs/architecture/FILE_SERVICE_CONTRACT.md` | Доказательства критериев 2 и 7 синхронизированы с этапами 1016–1017 | 157; число строк не изменилось |
| `CHANGELOG.md` | Хронология результатов | +3 / −0 | обновлён |
| `docs/roadmap/KERNEL_CHECKLIST.md` | Состояние этапа в чек-листе | +1 / −0 | обновлён |
| `docs/roadmap/KERNEL_ROADMAP.md` | Текущая проверенная точка | +1 / −0 | обновлён |
