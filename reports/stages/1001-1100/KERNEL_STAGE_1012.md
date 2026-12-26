# Этап 1012 — SAFE-09 / FS-01: содержимое после перезапуска службы

**Результат: ограниченный UP/QEMU PASS.** После ATA WRITE EIO supervisor заменил FS-01; новая служба через CPL3-маршрут открыла `HELLO.TXT`, прочитала и сверила все 600 байт с fixture. Старый handle остался `IPC_STALE`, запись запрещена, закрытие прошло, буфер и полномочия очищены.

## Изменения

- Acceptance-gate допускает replacement FS-01 без штатного счётчика `progress=5` только в явно включённом failure-restart профиле.
- Критерий перезапуска ожидает фактическую длину READ 600 байт и требует проверки каждого байта, stale-handle isolation, отказа WRITE, CLOSE и cleanup.
- QEMU host acceptance учитывает пять дополнительных секторов данных файла и требует restart/content маркер.
- Предэтапный Office Git backup: `30a93fb5ace470dd32f1254598f51ee3abcc2bb6`.

## Приёмка

- Сборка: `python tools/host/build.py --platform-case blk-route --platform-count 4 --blk-request-count 1 --blk-request-lba 0 --blk-fixture-sectors 66581 --blk-repeat-requests 4 --blk-fs-multicluster --blk-fs-handle-matrix --blk-fs-failure-restart-test --blk-fs-public-write-test --blk-fs-public-write-lifecycle-test --blk-write-error-test --out TEMP/stage1012-fs-restart-content-v44` — PASS.
- QEMU: `python tools/host/qemu_acceptance.py --build TEMP/stage1012-fs-restart-content-v44 --timeout 120` — PASS, QEMU 11.1, q35/TCG, UEFI, UP/1 CPU, 128 MiB; штатный `KERNEL: halt`.
- Гостевой итог: 4 компонента, 0 faults, 227 возвращённых страниц. QMP: 18 reads / 9216 Б, одна failed WRITE, 0 successful writes, 0 FLUSH.
- Проверка содержимого: 600 байт сверены; replacement READ/WRITE/CLOSE и повторный stale handle прошли критерии. Page grant revoke допускает `IPC_STALE` после detach; unmap=0, reservation release=0, cleanup=1.
- Fixture SHA-256 до/после совпал: `7e5aa509865198a5b41412ef790bf732027452c07f5c413a357f56be42dedccc`.
- Образ SHA-256: `693a90a86dc62d4d9d13e95b871a3b2fe4598ce2497be2292f8dc50bd93afe32`; EFI loaded image 4,882,432 байта.

## Границы

Это один гостевой профиль ATA WRITE EIO. Этап не проверяет содержимое после FLUSH EIO/timeout, crash recovery после reboot, power-loss, долговечность на физическом накопителе, конкурентный TOCTOU, SMP или полную K8-регрессию. Следовательно, этап 1012 завершён, но родительский SAFE-09 остаётся открытым.

## Файлы

Изменены относительно предэтапного Office snapshot `30a93fb5ace470dd32f1254598f51ee3abcc2bb6`:

| Файл | Назначение | Строк всего | Добавлено/удалено |
|---|---|---:|---:|
| `src/kernel/core/platform_acceptance.gsl` | Gate replacement-службы и критерий перезапуска | 2 977 | +4 / −4 |
| `tools/host/qemu_acceptance.py` | Ожидаемые QMP чтения при передаче payload | 8 194 | +4 / −2 |
| `tools/host/platform_check.py` | Обязательный guest marker и результат payload-проверки | 6 177 | +7 / −4 |
| `docs/roadmap/KERNEL_CHECKLIST.md` | Архив этапов 1009–1012 | 2 354 | +4 / −0 |
| `docs/roadmap/KERNEL_ROADMAP.md` | Текущая проверенная точка 1012 | 798 | +1 / −0 |
| `CHANGELOG.md` | Хронологическая запись PASS | 13 059 | +7 / −0 |

Созданы `docs/stages/KERNEL_STAGE_1012.md` (38 строк) и `docs/reports/control-center/SAFE-09-FS01-RESTART-CONTENT-1012-PASS.md` (20 строки); подробный рабочий журнал — `docs/reports/control-center/SAFE-09-FS01-RESTART-CONTENT-1012.md` (79 строк). Ключевые результаты: `build-report.json` (304 строки), `boot-report.json` (2 359 строк), `boot.log` (2 028 строк), `blk-route-qemu-trace.log` (694 строки); весь каталог v44 содержит 71 файл. Остальные компиляционные артефакты лежат там же.
