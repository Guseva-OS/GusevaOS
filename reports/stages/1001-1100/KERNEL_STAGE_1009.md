# Этап 1009 — SAFE-09 / FS-01: публикация обновлённого файла

**Результат: ограниченный UP/QEMU PASS.** Проверен существующий публичный маршрут записи FS-01 через FSW1/redo: CPL3-клиент отправляет запись, FS-01 публикует транзакцию, а хост после завершения гостя независимо проверяет итоговый образ.

## Реализация

- Исправлена проверка параметров build-профиля публичной записи: обычный write больше не требует включения fault injection.
- Для обычной публичной записи QEMU использует файловый COW overlay. После штатного завершения гостя overlay сводится во временный raw-образ и проверяется независимо от гостевого ACK.
- Добавлена проверка дескриптора redo, целевого сектора файла, совпадения с redo payload, сохранности остальных байтов и очистки commit record.
- Профиль публичной записи ожидает собственный гостевой маркер `FS01_PUBLIC_WRITE_COMMIT_PASS`; общие маркеры и счётчики другого BLK-сценария к нему не применяются.
- Исправлено чтение диагностических полей клиента и FS-01 из соответствующих областей памяти; добавлен отдельный успешный маркер маршрута.

## Приёмка

- Сборка: `TEMP/stage1009-fs-publication-r9`; профиль `blk-route`, 4 CPL3-компонента, fixture 66 581 сектор.
- Команды:
  - `python tools/host/build.py --platform-case blk-route --platform-count 4 --blk-fixture-sectors 66581 --blk-request-count 1 --blk-request-lba 0 --blk-repeat-requests 4 --blk-fs-multicluster --blk-fs-handle-matrix --blk-fs-public-write-test --out TEMP/stage1009-fs-publication-r9`
  - `python tools/host/qemu_acceptance.py --build TEMP/stage1009-fs-publication-r9 --timeout 90`
- Build и QEMU завершились PASS; QEMU 11.1.0, q35/TCG, UEFI, UP/1 CPU, 128 MiB; exit 0, CPU halted, faults=0.
- Гость: `FS01_PUBLIC_WRITE_COMMIT_PASS`, `BLK_ROUTE_PUBLIC_WRITE_PASS`; клиентская запись завершена без ошибки, отправлено 0, получено 64 байта, ответ ID 9116 проверен; права 3/3-required 2, authorization 0, rights matrix 11; 11 BLK-запросов.
- SHA-256 загрузочного образа: `f1318facc06d0b29317f3048447c319694c2b8ae9c5c85e08783aa379883434b`.
- Хостовая проверка `fs01-public-write-publication.json`: PASS. Гость завершился до read-back; descriptor LBA 12 указывает на home LBA 1059 и redo payload LBA 11; сектор файла совпадает с payload, оставшиеся 504 байта не изменились, commit record очищен. Изменены только LBA 11, 12 и 1059.
- Fixture hash до/после гостя одинаков: `7e5aa509865198a5b41412ef790bf732027452c07f5c413a357f56be42dedccc`; сводный COW-образ: `1a67cb1998750fef9aea1470988b03a08f98434686ff1b9c9b673b83ca7db312`.

## Границы

Результат доказывает публикацию одной ограниченной файловой записи и host-side read-back в QEMU file-backed COW образе. Он не доказывает внезапное отключение питания, физическую долговечность носителя, конкурентную запись/TOCTOU или полную K8-регрессию. SAFE-09 и родительская карточка остаются открытыми.

## Файлы реализации

Изменены `tools/host/build_impl.py` (1 240 строк), `tools/host/qemu_acceptance.py` (8 192 строки), `tools/host/platform_check.py` (6 174 строки) и `src/kernel/core/platform_acceptance.gsl` (2 977 строк; итоговые размеры файлов, не число добавленных строк). Артефакты сборки и проверок сохранены в `TEMP/stage1009-fs-publication-r9/`.
