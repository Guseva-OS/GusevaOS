# Этап 1013 — SAFE-09 / FS-01: сгруппированное чтение после restart

**Результат: ограниченный UP/QEMU PASS, 3/3 профиля.** Проверены оставшиеся FLUSH EIO, WRITE timeout и FLUSH timeout после supervisor restart FS-01.

## Изменения

- Групповая кампания теперь требует guest marker проверки содержимого после restart и ожидает 18 QMP sector reads / 9216 Б вместо прежних 13/6656 Б.
- Критерий host campaign включает replacement READ payload, handle isolation, запрет WRITE, stale generation и cleanup.
- Предэтапный Office Git backup: `10b2c1791f88807e5c8533bf2a1b6631de36fda3`.

## Приёмка

- Команда: `python tools/host/fs_public_write_lifecycle_campaign.py --restart-after-failure --profiles flush-eio write-timeout flush-timeout --out TEMP/stage1013-fs-restart-content-matrix --timeout 120` — all_pass=true.
- Три QEMU 11.1 q35/TCG UEFI UP/128 MiB профиля завершились PASS и `KERNEL: halt`; каждый подтвердил payload 600 Б и маркеры restart/lifecycle/reopen.
- В каждом профиле QMP: 18 reads / 9216 Б. FLUSH EIO: 1 failed FLUSH + 1 accepted WRITE/512 Б. WRITE timeout: 1 accepted WRITE/512 Б. FLUSH timeout: 1 accepted WRITE/512 Б + 1 FLUSH.
- Во всех трёх fixture SHA изменился с исходного `7e5aa509865198a5b41412ef790bf732027452c07f5c413a357f56be42dedccc` на `80a592fbbb7b50b6f77d95603c9156aec4eebf9dc20b62d9ec3c4497a53da637`: запись была принята до позднего отказа. Rollback и долговечность не заявляются.
- Итоговая сводка: `TEMP/stage1013-fs-restart-content-matrix/campaign-report.json`.

## Статус SAFE-09

Этапы 1012 и 1013 вместе закрывают post-restart content validation для WRITE EIO, FLUSH EIO, WRITE timeout и FLUSH timeout. Родитель SAFE-09 остаётся открытым по требованиям файловой службы из `FILE_SERVICE_CONTRACT.md`: TOCTOU, защита системных объектов/пакетов, атомарность/rollback, границы отказов и полная K8. Физическая долговечность и power-loss требуют отдельной аппаратной проверки.

## Файлы

- Изменён `tools/host/fs_public_write_lifecycle_campaign.py` — критерий 18/9216 и требование payload PASS.
- Созданы `docs/stages/KERNEL_STAGE_1013.md` и `docs/reports/control-center/SAFE-09-FS01-RESTART-CONTENT-MATRIX-1013-PASS.md`.
- Артефакты сборок и QEMU сохранены в `TEMP/stage1013-fs-restart-content-matrix/`.

## Состав этапа

- `tools/host/fs_public_write_lifecycle_campaign.py` — приёмочная матрица требует post-restart content marker и 18/9216 QMP read count; 215 строк, изменение относительно pre-stage backup: +6/-6.
- `docs/architecture/FILE_SERVICE_CONTRACT.md` — актуализирован статус runtime/restart по доказательствам 1002, 1007, 1011–1013; 142 строки, +3/-3.
- `CHANGELOG.md` — запись этапа и границы результата; 13 065 строк, +6/-0.
- `docs/roadmap/KERNEL_CHECKLIST.md` — пункт 1013; 2 355 строк, +1/-0.
- `docs/roadmap/KERNEL_ROADMAP.md` — сводка 1013; 799 строк, +1/-0.
- `docs/stages/KERNEL_STAGE_1013.md` — отчёт этапа; число строк приводится в приложенном Control Center отчёте.
- `docs/reports/control-center/SAFE-09-FS01-RESTART-CONTENT-MATRIX-1013-PASS.md` — отчёт/доказательства, число строк приводится в приложенном Control Center отчёте.
- `TEMP/stage1013-fs-restart-content-matrix/` — результаты кампании, 220 файлов: сборочные отчёты, QEMU/UART/QMP логи и образы трёх профилей.

