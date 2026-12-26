# Этап 1019 — SAFE-09 / FS-01: закреплённый объект при TOCTOU-подмене записи каталога

**Результат: ограниченный UP/QEMU PASS. Этап принят в указанном объёме. Карточка SAFE-09-905 остаётся «В работе»; SAFE-09 целиком не закрыт.**

## Что подтверждено

Свежий CPL3-маршрут `file client → FS-01 → BLK-01 → ATA driver` выполнил `OPEN(path)` для `HELLO.TXT`, закрепил объект с кластером 5 и generation 1, затем после preflight заменил запись каталога на кластер 6. FS-01 перечитала запись каталога и клиент подтвердил исходный payload через ранее закреплённый объект, несмотря на замену пути.

Подтверждающие гостевые маркеры: `FS01_OPEN_TOCTOU_PINNED_PASS`, `BLK_ROUTE_PASS`, `KERNEL: halt`. QEMU host acceptance завершилась `PASS`, `cpu_halted=true`; 4 CPL3-компонента, 172 страницы возвращены, faults=0.

| Среда | Результат |
| --- | --- |
| QEMU 11.1.0, q35/TCG, UEFI, 128 MiB, 1 CPU | PASS |
| QMP чтения | 12 операций / 6 144 Б |
| QMP запись каталога | 1 успешная запись / 512 Б |
| QMP ATA FLUSH | 1 успешный FLUSH после записи |
| Ошибочные READ/WRITE/FLUSH | 0 |
| SHA-256 исходной fixture до/после | `7e5aa509865198a5b41412ef790bf732027452c07f5c413a357f56be42dedccc` — без изменений на базовом образе COW |
| SHA-256 собранного EFI-образа | `29d873d2ea0e59e1aade995a8e47c8279410ba673db4e8372f807126eb74ec12` |

## Исправления этапа

- Для slot 3 в режиме 79 общий gate больше не требует `workload_progress=5`: FS-01 не публикует этот общий счётчик. Gate требует нулевую ошибку компонента; последующая проверка SAFE-09 подтверждает конкретные результаты TOCTOU-маршрута.
- Host acceptance теперь ожидает ровно одну 512-байтовую запись записи каталога и следующий за ней один FLUSH. Это соответствует контракту ATA-драйвера `WRITE + FLUSH`.
- Исправлено диагностическое описание `cluster 4` на `cluster 6`; гостевая проверка и marker подтверждают подмену 5 → 6.

## Границы доказательства

Это один объект и одна подмена на FAT32-compatible COW fixture в однопроцессорном QEMU. Не доказаны конкурентные изменения каталога, физический накопитель и его поведение при потере питания, произвольные файловые системы, полная K8-регрессия и остальные критерии SAFE-09. SAFE-09-905 и родительский SAFE-09 остаются открытыми.

Сборка: `python tools/host/build.py --out TEMP/stage1019-toctou-final-clean --platform-case blk-route --blk-fixture-sectors 66581 --blk-request-lba 0 --blk-request-count 1 --blk-repeat-requests 4 --blk-fs-multicluster --blk-fs-open-path-test --blk-fs-toctou-substitution`.

Приёмка: `python tools/host/qemu_acceptance.py --build TEMP/stage1019-toctou-final-clean --timeout 120`.

Артефакты: `TEMP/stage1019-toctou-final-clean/` (материал в рабочем архиве) (`build-report.json`, `boot-report.json`, `boot.log`). Предэтапный Office snapshot: `869d97965de6f069e73512d19f23fda3e2c6cccb`.
