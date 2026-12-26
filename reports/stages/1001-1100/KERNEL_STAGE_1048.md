# Этап 1048 — SAFE-09 / FS-01: сквозное чтение пути глубиной два каталога

**Результат: ограниченный UP/QEMU PASS.** CPL3-клиент открыл DOCS/SUB/HELLO.TXT через FS-01 → BLK-01 → ATA. Это исправляет обнаруженное расхождение: прежняя запись этапа 1028 описывала вложенный путь, но фактический профиль до этого этапа подтверждал только DOCS/HELLO.TXT с одним каталогом.

## Изменения

- Парсер относительного пути в FAT32 read-only fixture принимает два сегмента каталога и имя файла; предел глубины задан явно, произвольная глубина не реализована.
- FS-01 проходит второй каталог по найденному кластеру, проверяет его FAT-связь и читает запись файла через отдельный ограниченный BLK-запрос.
- CPL3-клиент передаёт DOCS/SUB/HELLO.TXT; host acceptance требует именно этот гостевой маркер и соответствующую nested-path фикстуру.
- Гостевая диагностика сообщает глубину из результата FS-01; неподтверждённое открытие файла не засчитывается.

## Предэтапный snapshot

Office Git: 9965214febdac72724c5eed896a652b8cf4e4eae (backup/stage-snapshots). Объект snapshot присутствует в локальном Git, а удалённая ветка Office указывает на тот же commit.

## Проверка

Сборка:

    python -X utf8 tools/host/build.py --platform-case blk-route --platform-count 4 --blk-request-count 1 --blk-request-lba 0 --blk-fixture-sectors 66581 --blk-repeat-requests 4 --blk-fs-multicluster --blk-fs-nested-path-test --out TEMP/stage1048-path-two-level-r4

QEMU:

    python -X utf8 tools/host/qemu_acceptance.py --build TEMP/stage1048-path-two-level-r4 --timeout 50

QEMU 11.1.0, q35/TCG, UP, 128 MiB: result=PASS, образ SHA-256 0a0d138f56460493169ad880cb6e7babb1a6a1d098f7b795cee34c07fecd6752. Гостевой маркер: FS01_NESTED_PATH_READ_PASS: CPL3 client opened DOCS/SUB/HELLO.TXT. QMP учёл 13 чтений / 6 656 Б, 0 записей, 0 FLUSH; SHA-256 фикстуры до/после совпал (494a5bb7681ee22b0d62cc3b4c5e34ffc138715fc87cca682c41d7a5c5fa2167). Создано и запущено 4 компонента, возвращено 174 страницы, faults=0.

Артефакты: TEMP/stage1048-path-two-level-r4/boot-report.json, qemu-acceptance.txt, boot.log, build-report.json.

## Границы

Подтверждён один read-only путь с двумя каталогами в одном UP/QEMU профиле. Это не произвольное разрешение глубины, не Unicode/LFN, не конкурентная изоляция нескольких файловых клиентов, не K8-регрессия, не защищённый runtime package store и не приёмка физического накопителя. SAFE-09 остаётся открытым: этап продвигает только проверку пути FS-01 и не закрывает критерии системного хранилища и доверия к пакетам.
