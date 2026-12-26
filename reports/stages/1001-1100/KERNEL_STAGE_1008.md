# Этап 1008 — SAFE-09 / FS-01: сквозная матрица OPEN для вложенных путей

**Статус:** PASS в ограниченной UP/QEMU-приёмке; SAFE-09 остаётся открыт.

## Цель

Одной сгруппированной кампанией проверить реальный CPL3 `OPEN(path)` для допустимого вложенного пути и отказных путей traversal, абсолютного начала и пустого сегмента. Отказ должен произойти в FS-01 до FAT lookup и выдачи handle; BLK/ATA не должен читать данные файла.

## Исправление профиля traversal

Предыдущий прогон `dotdot` использовал старый отрицательный профиль отдельного имени 8.3, а не новый API пути. Он получал `IPC_DENIED`, но старый guest verifier ожидал набор диагностик от другого профиля и корректно остановился с FAIL. Этот результат не засчитывался.

Текущий профиль передаёт `../HELLO.TXT` в реальный CPL3 OPEN и запускает существующий `fat32_относительный_путь_разобрать`. Парсер отвергает traversal-сегмент до FAT lookup. Ранее принятые проверки отдельных некорректных имён 8.3 остаются результатами этапа 1004 и не выдаются за проверку произвольного пути.

## Приёмка

- Предэтапный Office Git snapshot: `edef6eb6f6ed73e8364cb473f0a076af3727ef0a` (`office/backup/stage-snapshots`).
- Одна кампания: `TEMP/stage1008-fs-open-path-matrix/campaign-final/campaign-report.json`, `all_pass=true`, 4/4 build+QEMU.
- QEMU 11.1.0, q35/TCG, UEFI, 128 MiB, один CPU; все гости завершились с `result=PASS`, `cpu_halted=true`, 4 CPL3-компонента и 0 faults.
- `DOCS/HELLO.TXT`: успешный OPEN→READ, `FS01_NESTED_PATH_READ_PASS`; 162 страницы возвращены; QMP — 12 секторных чтений / 6144 Б, 0 записей и 0 FLUSH. Fixture SHA-256 до/после совпал: `e0bfa87928eef9380a8eb2b66561d0f0cbdfedb38bcba4a47a4797ccc62da248`.
- `../HELLO.TXT`, `/HELLO.TXT`, `DOCS//HELLO.TXT`: каждый получил `FS01_OPEN_INVALID_NAME_PASS` и `BLK_ROUTE_OPEN_REJECT_PASS`; QMP — 6 секторных чтений / 3072 Б (только ожидаемый metadata/boot маршрут), 0 записей и 0 FLUSH. Каждый fixture SHA-256 до/после совпал: `7e5aa509865198a5b41412ef790bf732027452c07f5c413a357f56be42dedccc`.
- Образы SHA-256: nested `36635b6ac81726fc829aa7e9fab2703d6cea5bb4129a4f1c73dc3a69e25922bc`; traversal `5bd38be331624b1d1e37a3d8c1662aafd55e2818e7031948243afe6fab6a0317`; absolute `c8f36e11d4a71d59c0a23bfc2cbb731e42be69f157872c98c576579ca243d98d`; empty segment `d065333e3749c06ef56c99d37a7ff901866fc306fbe1e0eb779bf0b65547062f`.

## Границы

Подтверждены только три отказных пути и один положительный путь на одном CPU в QEMU с FAT32 fixture. Не подтверждены произвольная глубина каталогов, конкурентный TOCTOU, физический накопитель/power-loss, полная K8-регрессия или завершение SAFE-09/KERNEL 1.0. Родительский пункт SAFE-09 остаётся открытым.

## Файлы и артефакты

- `tools/host/build_impl.py` — новый профиль пути traversal.
- `src/apps/fs01_клиент_запроса.gsl` — передача `../HELLO.TXT` через реальный OPEN path buffer.
- `src/kernel/core/platform_acceptance.gsl` — приёмка path mode 5 и точный гостевой PASS marker.
- `tools/host/platform_check.py`, `tools/host/qemu_acceptance.py` — классификация отказного path-профиля и QMP acceptance.
- `tools/host/fs01_open_name_campaign.py` — единый сгруппированный набор из четырёх случаев.
- `TEMP/stage1008-fs-open-path-matrix/campaign-final/` — build/QEMU отчёты и логи четырёх случаев; `all_pass=true`.
- `TEMP/stage1008-fs-open-path-matrix/traversal-new/` — отдельная первоначальная проверка нового traversal профиля; образ совпал с образом traversal в итоговой кампании.

Сравнение шести изменённых исходных/host файлов с предэтапным Office snapshot: добавлено 74 строки, удалено 27. Точные дельты и число строк каждого созданного отчёта приведены в отчёте Control Center (материал в рабочем архиве).
