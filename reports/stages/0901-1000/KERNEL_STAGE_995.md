# Этап 995 — SAFE-09 / FS-01: открытие дочернего объекта и полный цикл файлового handle

**Статус: PASS (ограниченная UP/QEMU-приёмка). SAFE-09 остаётся открытым.**

## Результат

Клиент CPL3 сформировал имя `HELLO.TXT` в отдельной странице, выдал read-only grant и передал token FS-01 через IPC. FS-01 подключила grant, проверила каноническое имя и соответствие записи в текущем FAT32 root fixture, затем отсоединила страницу. Клиент получил handle, прочитал объект, получил `IPC_DENIED` на WRITE, закрыл handle, открыл объект повторно и подтвердил `IPC_STALE` для старого поколения.

В одном запуске `--blk-repeat-requests 4 --blk-fs-multicluster --blk-fs-handle-matrix` также прошли FAT32 путь, повторные чтения и матрица из 11 решений по правам. Гостевой маркер `FS01_OPEN_CHILD_LIFECYCLE_PASS` проверяет token/page/name/detach, ответ close `9130`, handle повторного открытия и stale-ответ. Маркер `FS01_PUBLIC_WRITE_IPC_DENIED_PASS` подтверждает реальный IPC-запрос `9116/method 4`, отказ на read-only handle и принятый клиентом ответ до BLK/ATA.

## Проверка

- Сборка профиля `blk-route`: **BUILD PASS**, EFI образ 4,755,456 байт.
- QEMU 11.1, q35/TCG, один CPU, 128 MiB: **PASS**, штатный `KERNEL: halt`, QEMU acceptance завершился с кодом 0.
- SHA-256 образа: `08760bf681614a8274893964a941d31a61a90552857199ca8879f4f70a30ed85`.
- Гостевые доказательства: grant token `9`; mapped page `34360819712`; name validation/detach `0/0`; close reply `9130/value 0/status 1`; старый handle после reopen вернул `IPC_STALE` (`18446744073709551593`).
- В сценарии публичная запись не выполнялась: FS-01 вернула `IPC_DENIED` до передачи WRITE в BLK/ATA. Это подтверждается гостевыми маркерами; отдельная статистика QMP backend writes в принятом результате не предоставлена.
- Host acceptance проверка FAT32 сверена с фактическим гостевым маркером `...verified through CPL3 BLK reads`; ранее устаревшая строка проверки не совпадала с успешным сообщением гостя.

## Границы

Подтверждён только один канонический файл `HELLO.TXT` в существующем корневом fixture. Не подтверждены произвольный каталог/вложенные каталоги, неизвестное имя и неверный том в этом сквозном профиле, конкурирующие клиенты, перезапуск FS-01 под supervisor, физический накопитель и полная K8-регрессия. Это не закрывает SAFE-09 и не является общей готовностью файловой системы.

## Изменённые файлы

- `src/apps/fs01_клиент_запроса.gsl`
- `src/services/fs01_файловая_служба.gsl`
- `src/kernel/core/platform_acceptance.gsl`
- `tools/host/platform_check.py`
- `docs/stages/KERNEL_STAGE_995.md`
- `docs/reports/control-center/SAFE-09-FS01-OPEN-CHILD-995.md`
- `CHANGELOG.md`
- `docs/roadmap/KERNEL_CHECKLIST.md`
- `docs/roadmap/KERNEL_ROADMAP.md`

Pre-stage Office Git snapshot: `6da489f8ba0f5b69e7b803a0c60f8ba3592de6d1`.
