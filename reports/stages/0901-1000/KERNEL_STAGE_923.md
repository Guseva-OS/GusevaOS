# Этап 923 — SAFE-09: два сектора через полный CPL3 BLK-01 маршрут

**Статус:** PASS для одного read-only запроса LBA 2/count 2 через три независимых CPL3-компонента. SAFE-09 остаётся открыт.

## Реализовано

- Клиент подал BLK-01 запрос на два соседних сектора и проверил данные обоих после ответа отдельной CPL3 block-службы.
- Служба проверила запрос, передала параметры и owner-issued shared-page token отдельному CPL3 ATA PIO-драйверу, дождалась reply, проверила `sectors_done=2`, скопировала 1024 байта и закрыла маршрут.
- Драйвер выполнил ATA `READ SECTORS` для LBA 2/count 2. Гость проверил обе тестовые последовательности: LBA 2 — first/last `4951/23130`, checksum `998003840`; LBA 3 — `9320/49980`, checksum `1106054656`.
- Host acceptance создал отдельный LBA 3 fixture и требует QMP ровно 1024 байта чтения, ноль write operations/bytes, неизменный SHA-256 и гостевой PASS marker.

## Проверка

- Предэтапный Office Git snapshot: `055d45240508d66e71432c2cc135280e47095cbe`.
- Сборка: `python -X utf8 tools/host/build.py --platform-case blk-route --out TEMP/stage923-blk-multiroute` — PASS.
- QEMU: `python -X utf8 tools/host/qemu_acceptance.py --build TEMP/stage923-blk-multiroute --timeout 60` — PASS, QEMU 11.1.0, q35/TCG, UP/128 MiB; CPU завершил сценарий halt.
- Image SHA-256 `ffe2b8970b5094ad691ff1423024303823ef7598a3b51c5065900d649e9d3f51`. Fixture hash до/после `4dd9fc029f829234502c0c577ef1cd56b6fa5802b5a3e388b09fbb4c4cfaaea4`; QMP: 1024 read bytes, 0 writes.
- 3 компонента, faults=0, 57 страниц освобождены; PMM: 18 859 всего, 18 855 свободны, 4 живые, allocation failures=0; остаточные capabilities/requests/device leases/object references=0.

## Границы

Проверен только один count=2 запрос с фиксированным LBA 2 в QEMU. Не доказаны весь диапазон count=1..8, повторы/переполнение/границы буфера в полном маршруте, cancel/timeout/device error/owner exit, физический накопитель и файловая система. У текущего одного 4-KiB shared-page профиля первые 64 байта заняты служебным заголовком: остаётся 4032 байта, то есть 7 полных секторов. Спецификация BLK-01 допускает 8; до проверки count=8 требуется вынести заголовок из страницы данных или применить multi-page grant. Это расхождение явно оставлено открытым.

## Файлы этапа

- Созданы: `docs/stages/KERNEL_STAGE_923.md` (28 строк), `docs/reports/control-center/SAFE-09-BLK-MULTI-923.md` (11 строк), `TEMP/stage923-safe09-task.json` (10 строк).
- Артефакты QEMU: `boot-report.json` и `qemu-acceptance.log` (по 674 строки/36 600 B), `boot.log` (332 строки/14 129 B); каталог сборки содержит 105 файлов (43 044 434 B).
- Дельты относительно snapshot `055d45240508d66e71432c2cc135280e47095cbe`: клиент GSL +10/−5; block-служба +7/−7; platform driver +5/−3; acceptance GSL +3/−3; QEMU host acceptance +9/−7; BLK-01 contract +3/−3; checklist +3/−1; roadmap +2/−0; CHANGELOG +6/−0 строк.