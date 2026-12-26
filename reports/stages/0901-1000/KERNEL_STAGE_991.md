# Этап 991 — SAFE-09 / FS-01: групповая матрица отказов публичной записи

**Статус: ограниченный UP/QEMU PASS, 4/4 профиля.** Одна кампания проверила публичный FSW1 write-путь через CPL3-клиент, FS-службу, BLK-службу и ATA PIO при четырёх типах отказа устройства.

## Результаты

| Профиль | Гостевой результат | QMP для ATA backend | SHA-256 временного ATA fixture после профиля |
| --- | --- | --- | --- |
| WRITE EIO | `FS01_PUBLIC_WRITE_DEVICE_FAILURE_PASS`; ошибка принята клиентом, том и handle деактивированы, успех не заявлен | 7 reads / 3584 Б; 0 успешных writes; 1 failed write; 0 FLUSH | `a7990f7a25e74754cc139dd830e6403c276b231caeebd3758470e999cc565916` |
| FLUSH EIO | Тот же fail-closed guest marker | 7 reads / 3584 Б; 1 write / 512 Б; 1 failed FLUSH | `13f82ed90e34b2e228aaf3c98d480d83be5530fb0b4c677d22d470376efb788b` |
| WRITE timeout | Тот же fail-closed guest marker; результат записи считается неопределённым | 7 reads / 3584 Б; 1 write / 512 Б; backend timeout, без QMP failed-write счётчика | `13f82ed90e34b2e228aaf3c98d480d83be5530fb0b4c677d22d470376efb788b` |
| FLUSH timeout | Тот же fail-closed guest marker; durability не подтверждена | 7 reads / 3584 Б; 1 write / 512 Б; 1 завершённый FLUSH, timeout операции не отражён как failed FLUSH | `13f82ed90e34b2e228aaf3c98d480d83be5530fb0b4c677d22d470376efb788b` |

Все 4 build/QEMU вызова завершились кодом 0. Для каждого гостевой журнал подтвердил `write response ID=9116`, `status=1`, `client acknowledged error=1`, `accidental success=0`, `transaction result=5`, `volume active=0`, `object active=0`; host QMP подтвердил 7 чтений/3584 Б. Кампания остановила критерий на FS-01 отказном маркере; последующие общие BLK-запросы не относятся к этой матрице. QEMU 11.1, q35/TCG, UP, 128 MiB.

Каждый профиль создавал собственный временный raw fixture; write-side blkdebug работал напрямую с ним. Каталог QEMU временный и удаляется после прогона; исходники проекта не являются дисковым backend. Первичные build/QEMU логи и четыре JSON отчёта сохранены в `TEMP/stage991-fs-public-write-faults/`; сводка кампании (материал в рабочем архиве).

## Изменённые файлы

- `src/apps/fs01_клиент_запроса.gsl` — обработка ожидаемого IPC timeout/error и фиксация ответа клиентом.
- `src/services/fs01_файловая_служба.gsl` — fail-closed деактивация тома/объекта при публичном write device failure.
- `src/kernel/core/platform_acceptance.gsl` — гостевая проверка ответа, состояния FS и очистки блоковых полномочий.
- `tools/host/build_impl.py` — допустимые параметры совмещённого профиля публичной записи и одной ATA write-side инъекции.
- `tools/host/platform_check.py` — критерии отдельного FS-01 отказного маршрута.
- `tools/host/qemu_acceptance.py` — выбор границы целевого acceptance и проверка QMP счётчиков.
- Документация этапа, Control Center, changelog и checklist.

## Ограничения

Это ограниченная UP/QEMU проверка одной записи через ATA PIO/blkdebug на свежем временном raw fixture. Изменённый hash после завершившейся записи отражает временный файл теста, а не физическую долговечность или сохранность пользовательского диска. Не проверены физическое отключение питания, физический накопитель и его кэш, параллельные писатели и полная K8-регрессия. SAFE-09/FS-01 остаётся открытым.

## Резерв перед этапом

Office Git snapshot: `559061a4d100450e92580c43185124c7b977c17d` (`office/backup/stage-snapshots`).

## Файлы этапа и строки

| Файл | Строк |
| --- | ---: |
| `src/apps/fs01_клиент_запроса.gsl` | 153 |
| `src/services/fs01_файловая_служба.gsl` | 752 |
| `src/kernel/core/platform_acceptance.gsl` | 2885 |
| `tools/host/build_impl.py` | 1175 |
| `tools/host/platform_check.py` | 6056 |
| `tools/host/qemu_acceptance.py` | 7999 |
| `CHANGELOG.md` | 12903 |
| `docs/roadmap/KERNEL_CHECKLIST.md` | 2331 |
| `docs/roadmap/KERNEL_ROADMAP.md` | 770 |
| `docs/stages/KERNEL_STAGE_991.md` | 52 |
| `docs/reports/control-center/SAFE-09-FS01-PUBLIC-WRITE-DEVICE-FAULT-MATRIX-991.md` | 19 |

В `TEMP/stage991-fs-public-write-faults/` создано 13 артефактов. Построчный инвентарь: `campaign-report.json` — 91; каждый build log — 294; QEMU report/log: `flush-eio` — 1364/1364, `flush-timeout` — 1398/1398, `write-eio` — 1399/1399, `write-timeout` — 1399/1399 строк. QEMU report JSON дублирует содержимое stdout лога для быстрого чтения машинного результата.
