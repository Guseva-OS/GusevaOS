# Этап 970 — SAFE-09 / BLK-01: WRITE и FLUSH EIO

**Результат: ограниченная UP/QEMU-приёмка PASS; SAFE-09 остаётся открытым.** Два связанных профиля — ошибка команды ATA WRITE и ошибка ATA FLUSH после успешно завершённой WRITE — проверены в одном этапе. Новые номера для отдельных профилей не создавались.

## Критерий и фактический результат

Гостевой маршрут должен различать отказ записи и неопределённую долговременную сохранность после отказа FLUSH. В обоих случаях BLK-клиент получает `FAILED`, число опубликованных секторов равно нулю, его исходный буфер не меняется, запросные отображения освобождаются, ядро доходит до `KERNEL: halt` без fault.

| Профиль | Гостевое свидетельство | QEMU/QMP и ресурсы |
|---|---|---|
| WRITE EIO | `BLK_ROUTE_ATA_WRITE_ERROR_PASS`; команда WRITE выдана, FLUSH не выполнялся; ATA error code 11, raw status 65 (`ERR=1`, `DF=0`); ошибка дошла ATA-драйвер → BLK/FS-службы → клиент; `status=6`, `count=0`, sentinel буфера сохранён | QEMU: 1 failed write, 0 успешных write operations/bytes, 0 flush failures; fixture SHA-256 до/после одинаков: `4a6104adfcb0a033a312775179b2e5d8a8d599a3c1acf4e1e6cabdfcc370594f` |
| FLUSH EIO | `BLK_ROUTE_ATA_FLUSH_ERROR_PASS`; WRITE завершилась, FLUSH был предпринят и вернул ATA error 11/status 65; клиент получил `FAILED`, `count=0`, sentinel буфера сохранён. Результат записи отмечен как неопределённый, не как отменённый | QEMU: 1 успешная запись/512 Б и 1 failed flush; snapshot overlay отражает запись (hash `1ce8648941d72a95cd412f1940f272cea9e9d79da3151bed95a138c2071733d5`). Это не подтверждает долговременную сохранность на реальном носителе |

В обоих профилях QEMU 11.1.0, q35/TCG, UEFI, 128 МиБ, один CPU: 4 компонента запущены и завершены, 80 страниц возвращено, `faults=0`, итоговая приёмка `result=PASS`. Для FLUSH EIO отсутствие flush success намеренно не трактуется как откат уже выданной записи.

## Что исправлено

- В `src/drivers/platform_device.gsl` исправлена логика GSL `select` для распознавания ATA status `ERR`/`DF`. Прежнее условие теряло обычный `ERR=1, DF=0`, из-за чего WRITE EIO ошибочно считался успешным. Теперь драйвер обнаруживает raw status 65, возвращает код 11 и не запускает FLUSH после отказа WRITE.
- В `src/services/fs01_файловая_служба.gsl` исправлено ожидание теста сохранности клиентского буфера: WRITE-профиль теперь сравнивает с исходным `write_pattern`, а не с шаблоном read-only теста.
- В `tools/host/platform_check.py` BLK-маршрут больше не попадает в устаревшую ветку валидатора RES-05 общей страницы, которая безусловно требовала `platform-state.bin`. Это устранило ложный host failure после корректного `KERNEL: halt`.
- В `tools/host/qemu_acceptance.py` сохранены диагностические QMP/IDE-наблюдения и трасса ATA-команды для разбора ошибки backend.

## Запуски и артефакты

| Профиль | Команда сборки | Образ SHA-256 | QEMU acceptance |
|---|---|---|---|
| WRITE EIO | `python tools/host/build.py --platform-case blk-route --blk-write-error-test --blk-request-count 1 --blk-request-lba 10 --blk-repeat-requests 1 --out TEMP/stage970-write-eio` | `82a09ca4781d024d48ab0510a3388a106daee8c74c10d876495690734be2c5e4` | `python tools/host/qemu_acceptance.py --build TEMP/stage970-write-eio --timeout 20` — exit 0, PASS |
| FLUSH EIO | `python tools/host/build.py --platform-case blk-route --blk-flush-error-test --blk-request-count 1 --blk-request-lba 10 --blk-repeat-requests 1 --out TEMP/stage970-flush-eio` | `825f537a3741cc08c614d6f78938da5c1da6397e64aad7eb96e719eee729bd4e` | `python tools/host/qemu_acceptance.py --build TEMP/stage970-flush-eio --timeout 20` — exit 0, PASS |

Оба QEMU acceptance JSON сохранены (по 798 строк каждый). Для каждого профиля `boot.log` — 452 строки, `build-report.json` — 279 строк; рядом лежат QEMU/QMP и ATA trace артефакты в `TEMP/stage970-*`.

Предэтапный резерв в Office Git указан карточкой SAFE-09 как `cb9f413e5885b39b2af5243243475f7d7701d8fc`.

## Границы

Это контролируемая инъекция EIO в QEMU snapshot overlay, не физический диск. WRITE EIO доказывает отказ backend до успешной записи. FLUSH EIO доказывает лишь то, что устройство не подтвердило сброс: уже принятая WRITE остаётся с неопределённой долговременной сохранностью. Публичный BLK API и файловый путь не объявляются готовыми к пользовательской записи. Не проверены отмена уже переданной устройству операции, тайм-аут записи/сброса, crash recovery, power-loss, физический носитель и полная K8-регрессия. SAFE-09 остаётся открытым.

## Файлы этапа

- `docs/stages/KERNEL_STAGE_970.md` — полный отчёт этапа.
- `docs/reports/control-center/SAFE-09-BLK-WRITE-FLUSH-EIO-970.md` — запись для истории карточки SAFE-09.
- `TEMP/stage970-write-eio/qemu-acceptance-970.json` и `TEMP/stage970-flush-eio/qemu-acceptance-970.json` — сохранённые результаты QEMU.
- `CHANGELOG.md`, `docs/roadmap/KERNEL_ROADMAP.md`, `docs/roadmap/KERNEL_CHECKLIST.md` — актуальная точка и статус этапа.

Исходный код и host acceptance с правками в рамках SAFE-09: `src/drivers/platform_device.gsl`, `src/services/fs01_файловая_служба.gsl`, `src/kernel/core/platform_acceptance.gsl`, `tools/host/platform_check.py`, `tools/host/qemu_acceptance.py`. В рабочем дереве уже были более ранние незакоммиченные правки тех же больших файлов, поэтому их общий diff к HEAD не используется как размер изменений именно этапа 970.
