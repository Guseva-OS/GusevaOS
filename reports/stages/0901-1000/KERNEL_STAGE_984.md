# Этап 984 — SAFE-09 / FS-01: публичный IPC-запрос записи отклонён для read-only handle — PASS, ограниченный

**Результат:** реальный запрос из CPL3-клиента прошёл через IPC в независимую CPL3 файловую службу. Служба проверила owner, handle и требуемое право записи, вернула `IPC_DENIED` и успешно отправила IPC-ответ. Запрос остановлен до BLK/ATA dispatch.

## Приёмка

- Предэтапный Office snapshot: `851e60dd229974d2cfb0b516dd4a5ed6c05b8f0b`.
- Сборка: `python tools/host/build.py --platform-case blk-route --platform-count 4 --blk-request-count 1 --blk-request-lba 0 --blk-fixture-sectors 66581 --blk-repeat-requests 4 --blk-fs-multicluster --blk-fs-handle-matrix --out TEMP/stage984-public-write-denial-acceptance` — PASS.
- QEMU: `python tools/host/qemu_acceptance.py --build TEMP/stage984-public-write-denial-acceptance --timeout 40` — PASS; QEMU 11.1, q35/TCG, UP/128 MiB; гостевой `KERNEL: halt`, faults=0.
- Guest markers: `FS01_HANDLE_RIGHTS_MATRIX_PASS` (11 случаев), `FS01_PUBLIC_WRITE_IPC_DENIED_PASS`, `BLK_ROUTE_PASS count=2`; четыре CPL3-компонента, 101 освобождённая страница.
- QMP: 6 чтений секторов / 3072 Б, 0 записей, 0 FLUSH; исходный fixture SHA-256 `a7990f7a25e74754cc139dd830e6403c276b231caeebd3758470e999cc565916` совпал после прогона.
- Финальный образ SHA-256: `e57a9899c2d409ab4021080246c749b60ab369f9c9102b39cfdc05f30d105886`.

## Граница результата

Подтверждён только fail-closed для записи по read-only handle и успешная доставка ответа файловой службы ядром. Это не успешная запись файла: валидный RW handle, публичная запись с redo commit, recovery после прерывания, TOCTOU и физическая долговечность здесь не проверялись. SAFE-09 и карточка `SAFE-09-905` остаются открытыми.
