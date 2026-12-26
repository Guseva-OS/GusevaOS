# Этап 926 — SAFE-09: сквозная граница ёмкости BLK-01

**Статус:** PASS для целевого однопроцессорного QEMU-сценария. SAFE-09 остаётся открыт.

## Реализация

- В 1-MiB тестовый ATA-образ (2048 секторов) добавлен непустой уникальный сектор LBA 2047.
- CPL3-драйвер проверяет первый/последний word и взвешенную checksum сектора LBA 2047; CPL3-клиент независимо сверяет возвращённые контрольные слова.
- QEMU-отчёт записывает размер и ёмкость fixture, запрошенный LBA/count и ожидания по данным для фактически выбранных секторов.
- Предел 2048 остаётся фиксированным тестовым/прототипным контрактом. Обнаружение ёмкости физического устройства не реализовано.

## Проверка

- Предэтапный Office Git snapshot: `5b761fde5ca925d7c6ed0b68aca03979a3f4b989`.
- QEMU 11.1.0, q35/TCG, UP/128 MiB; каждая строка ниже — отдельная свежая сборка и гостевой запуск:

| Сценарий | Гостевой маркер | QMP read | Итог |
|---|---|---:|---|
| LBA 2047/count 1 | `BLK_ROUTE_PASS` | 512 B | Данные/checksum проверены |
| LBA 2047/count 2 | `BLK_ROUTE_REJECT_PASS` | 0 B | Отказ до ATA I/O |
| LBA 2048/count 1 | `BLK_ROUTE_REJECT_PASS` | 0 B | Отказ до ATA I/O |

- Fixture во всех трёх профилях: 1 048 576 B / 2048 секторов; SHA-256 до/после `4a6104adfcb0a033a312775179b2e5d8a8d599a3c1acf4e1e6cabdfcc370594f`. Все QEMU отчёты PASS, writes=0, faults=0. Успешный сценарий возвратил 57 страниц; два отказа — по 53. Остаточные capabilities, IPC requests, device leases и object references — по 0.
- Образы: `TEMP/stage926-blk-last-sector` SHA-256 `eb8b135443eef79e11ee7d526a6fb29471f1a51e4e08312ffe7c489fc3d03155`; `TEMP/stage926-blk-overrun-two` `fff7030d6601f82d956fd05eb3c93d297386cd214cd42edf6e69e592358b5308`; `TEMP/stage926-blk-outside-one` `e169b7fb0e6f8dd9229d183efce6bfbcb5bd9ff233ca6af6ab9e972e9ce13746`.

## Ограничения

Проверены последний сектор и две конкретные комбинации за границей, а не все значения LBA/count. Лимит ёмкости задан константой 2048; ATA IDENTIFY и определение фактической ёмкости отсутствуют. Не проверены файловая система, физический накопитель, cancel/timeout/device error/owner exit, буферные отказные варианты и полная K8. BLK-01 остаётся ограниченным read-only прототипом; SAFE-09 открыт.

## Файлы и результаты этапа

- Созданы: `docs/stages/KERNEL_STAGE_926.md` (35 строк) и `docs/reports/control-center/SAFE-09-BLK-CAPACITY-926.md` (11 строк). Новых исходных файлов нет.
- Дельты относительно предэтапного snapshot: клиент BLK-01 +2/-2 строки; `src/drivers/platform_device.gsl` +19/-4; `tools/host/qemu_acceptance.py` +23/-5; контракт BLK +4/-4; чек-лист +2/-1; дорожная карта +1/-0; CHANGELOG +6/-0.
- Три каталога `TEMP/stage926-blk-last-sector`, `TEMP/stage926-blk-overrun-two`, `TEMP/stage926-blk-outside-one`: по 104 файла, всего 129 062 711 B. Build-логи: 3 файла / 744 строки / 91 162 B. QEMU-логи: 3 файла / 1 917 строк / 106 344 B в `work/stage926-*.log`. TEMP/work не входят в Office snapshot.
- Запусков Dev Shell и визуальной среды не было; полный K8 не запускался, так как изменены целевой BLK-маршрут и fixture и выполнены три свежих guest QEMU-сценария.
