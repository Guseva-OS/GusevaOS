# Этап 1026 — SAFE-09 / FS-01: сгруппированный post-failure restart matrix

## Результат

Ограниченный PASS в UP/QEMU: четыре профиля после отказа WRITE/FLUSH EIO или timeout завершились корректным restart FS-01, чтением и проверкой 600-байтового файла замещающей службой, отказом новой записи, закрытием handle, отклонением устаревшего handle и очисткой. Это подтверждает тестовый QEMU маршрут, не физическую сохранность данных.

## Проверка

Команда: `python -X utf8 tools/host/fs_public_write_lifecycle_campaign.py --restart-after-failure --profiles write-eio flush-eio write-timeout flush-timeout --out TEMP/stage1026-safe09-grouped --timeout 150` — `all_pass=true`; четыре свежих образа, четыре QEMU 11.1 q35/TCG UP запуска, каждый с `cpu_halted=true`.

Для всех профилей host-кампания подтвердила три гостевых маркера: `FS01_PUBLIC_WRITE_DEVICE_FAILURE_LIFECYCLE_PASS`, `FS01_PUBLIC_WRITE_DEVICE_FAILURE_REOPEN_PASS`, `FS01_PUBLIC_WRITE_FAILURE_RESTART_PASS`. Каждый маршрут прочитал 18 секторов/9216 Б, а замещающая служба проверила содержимое файла.

| Профиль | Инъекция / QMP | Результат носителя |
|---|---|---|
| `write-eio` | failed WRITE 1; успешных WRITE 0; FLUSH 0 | fixture hash не изменился: `7e5aa509…` |
| `flush-eio` | принятый WRITE 1/512 Б; failed FLUSH 1 | hash изменился на `80a592fb…`; долговечность не подтверждена |
| `write-timeout` | принятый WRITE 1/512 Б; FLUSH 0 | hash изменился на `80a592fb…`; исход операции при тайм-ауте не превращён в rollback |
| `flush-timeout` | принятый WRITE 1/512 Б; FLUSH 1 | hash изменился на `80a592fb…`; подтверждение долговечности отсутствует |

## Границы

Тесты применяют QEMU `blkdebug` и отдельную disposable ATA fixture. При позднем отказе/тайм-ауте запись могла быть принята устройством; rollback и физическая durability не заявляются. Не проверены cold boot/power loss на физическом накопителе, пакетная подпись/системный package store, универсальные файловые операции, конкурентные interleavings и полная приёмка SAFE-09. DEV-04 отдельно заблокирован до подключения физического тестового ПК.

## Снимок и артефакты

Предэтапный Office Git snapshot: `823d63d514f695d474c7bb157bab7bf6e3618606` (`backup/stage-snapshots`). Образ каждого профиля собран из текущей канонической папки; все результаты находятся в `TEMP/stage1026-safe09-grouped/`. Сводка кампании: `campaign-report.json`; в каждом каталоге профиля сохранены build/QEMU отчёты, UART/QMP журналы, EFI и disposable образ. Групповая кампания содержит 293 файла / 199 916 384 Б; предварительный одиночный прогон WRITE EIO сохранён в `TEMP/stage1026-safe09-current/` (74 файла / 49 976 520 Б). Отчёт Control Center: 41 строка.

