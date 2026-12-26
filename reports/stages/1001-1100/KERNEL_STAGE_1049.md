# Этап 1049 — SAFE-09 / FS-01: отказ file capability для всех прав boot-каталога

**Результат: ограниченный UP/QEMU PASS; SAFE-09 критерий 1 остаётся открытым.** Для четырёх kernel-owned идентификаторов встроенного boot package catalog ядро отклонило все 12 попыток выдать READ, WRITE или READ|WRITE capability по живому FS-01 IPC ticket.

## Изменение

FS-01 grouped acceptance теперь выполняет матрицу 4 object IDs × 3 rights masks: object ID 1–4, rights 1/2/3. Любая неожиданная выдача capability переводит профиль в FAIL; если ядро всё же создало capability, тест закрывает её, чтобы не оставить ресурс. Гостевой маркер и host acceptance требуют результат 12/12.

## Предэтапный snapshot

Office Git: 59161a8bb8c2db68cdef110ec1663e9db0608e11 (backup/stage-snapshots).

## Проверка

Сборка: python -X utf8 tools/host/build.py --platform-case blk-route --platform-count 4 --blk-request-count 1 --blk-request-lba 0 --blk-fixture-sectors 66581 --blk-repeat-requests 4 --blk-fs-multicluster --blk-fs-open-path-test --blk-fs-kernel-cap-matrix --out TEMP/stage1049-system-cap-rights

QEMU: python -X utf8 tools/host/qemu_acceptance.py --build TEMP/stage1049-system-cap-rights --timeout 90

QEMU 11.1.0, q35/TCG, UP/128 MiB завершился PASS; образ SHA-256 86ecdb2b995aa7fd9d98d01ca693be3b332eb10adc214fdb46e9c44a9416d972. Гостевой маркер: FS01_KERNEL_PACKAGE_NAMESPACE_PASS: boot-catalog IDs 1..4 reject READ/WRITE/RW kernel caps (12/12). Профиль также прошёл обычный FS-01 OPEN/READ. QMP: 11 чтений/5 632 Б, 0 записей и 0 FLUSH; fixture SHA-256 до/после одинаков (697898314aea260a3c3b63a5c6d4ff471efaaa9dbd9077b16709e6be01217672). 4 компонента, 160 страниц возвращено, faults=0, CPU остановлен.

Артефакты: TEMP/stage1049-system-cap-rights/boot-report.json, qemu-acceptance.txt, boot.log, build-report.json.

## Граница результата

Подтверждена только kernel-side невозможность выдать файловую capability на четыре встроенных package-catalog ID с любой из трёх масок прав. Это защищает текущие immutable boot packages от доступа через данный file-capability интерфейс. Не реализованы runtime system-package store и его create/replace/truncate/rename API; этот тест не проверяет запись в runtime-файлы, подпись отдельного GUP1, update/rollback, полную K8 или физический накопитель. Критерий 1 и SAFE-09 остаются открытыми.
