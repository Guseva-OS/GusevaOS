# Этап 942 — SAFE-09: ATA ERR и bounded DRQ polling timeout

**Статус: PASS для целевых профилей QEMU UP. SAFE-09 остаётся открыт.**

## Приёмка

- Сборка профилей и повторная QEMU-приёмка выполнены на изменённом исходнике: QEMU 11.1.0, q35/TCG, UEFI, 128 МиБ, один CPU.
- **Backend EIO после ATA READ:** сырой ATA status `65` (`ERR=1`, `DF=0`). Драйвер вернул failure `11`, служба — `10`, клиент — `FAILED/status=6/count=0`; sentinel буфера не изменился. QMP: `failed_rd_operations=1`, успешные чтения/байты и записи — `0`.
- **Задержанный backend и DRQ timeout:** команда READ принята; драйвер остановил опрос после предела `10 000`, вернул failure `13`. Сырой ATA status `208` (`BSY=1`, `DRQ=0`). Служба вернула `10`, клиент — `FAILED/status=6/count=0`, буфер не изменился. На снимке QMP завершённых чтений, байтов чтения, ошибочных завершённых чтений и записей не было.
- В обоих профилях: отображение драйвера снято, отображение клиента службы снято, scratch unmap/release вернули `0`; 3 компонента, `faults=0`, освобождено 59 страниц, ядро штатно остановлено. SHA-256 фикстуры до/после одинаков: `4a6104adfcb0a033a312775179b2e5d8a8d599a3c1acf4e1e6cabdfcc370594f`.

## Границы результата

Ограничение опроса подтверждено числом итераций, а не стенными часами: системные тики в этом профиле не продвигались во время цикла CPL3. Отложенная операция backend не была доказанно отменена; QMP показывает только отсутствие её завершения на момент снимка. Отдельный status с установленным `DF` не инъектировался; проверен фактический ATA `ERR`. Не проверены отмена уже выполняющейся операции, завершение клиента посреди I/O, физический накопитель и полная K8-регрессия. Эти границы не отменяют PASS двух профилей этапа 942 и не закрывают SAFE-09.

## Воспроизведение

```powershell
python tools/host/build.py --platform-case blk-route --platform-count 3 --blk-request-count 1 --blk-request-lba 2 --blk-expect-reject --blk-ata-io-error-test --out TEMP/stage942-ata-io-error
python tools/host/qemu_acceptance.py --build TEMP/stage942-ata-io-error --timeout 20
python tools/host/build.py --platform-case blk-route --platform-count 3 --blk-request-count 1 --blk-request-lba 2 --blk-expect-reject --blk-ata-timeout-test --out TEMP/stage942-ata-timeout
python tools/host/qemu_acceptance.py --build TEMP/stage942-ata-timeout --timeout 20
```

Полный протокол, QMP-счётчики, хеш фикстуры и размеры файлов приведены в отчёте Control Center (материал в рабочем архиве). Предэтапный Office Git snapshot: `fa3f527ce7b53879745ac1b6a492e0cc776509c0`.


## Повторная QEMU-приёмка на изменённом исходнике — 2026-12-02

По требованию не переходить к следующему BLK-этапу до PASS повторно собраны и приняты оба профиля: `TEMP/stage942-ata-io-error/` и `TEMP/stage942-ata-timeout/`. Оба `boot-report.json.result=PASS`; EIO: raw status 65, QMP failed reads 1, successful read/write 0; timeout: raw status 208 и 10 000 опросов, QMP завершённых read/write 0. В каждом профиле CPL3 driver → service → client вернули отказ, `count=0`, sentinel неизменён; 3 компонента, faults=0, 59 страниц освобождено; fixture SHA-256 unchanged. Свежие Image SHA-256: EIO `76adc475ae60474075338398731c570ace1f75282e4a792294ad9c7ea4ef7b2d`; timeout `89ea0a2178b13d7c26ff2205e46eb3f8c329f76e4fb5e872aa620c461155719e`. Это повторно подтверждает только заявленный объём этапа 942; его ограничения из раздела «Границы» остаются.

## Повторная проверка текущего исходника — 2026-12-02

Независимо пересобрал и повторно принял оба профиля в свежих каталогах `TEMP/stage942-recheck-20261202-ata-io-error/` и `TEMP/stage942-recheck-20261202-ata-timeout/`.

- **ATA EIO:** `boot-report.json.result=PASS`, образ SHA-256 `c960931f6931c4f1e9ddf2df2423dfb301ef8c46834d6024478732ab839b3fd0`; ATA status `65` (`ERR=1`, `DF=0`), QMP `rd_operations=0`, `failed_rd_operations=1`, `rd_bytes=0`; CPL3 маршрут вернул `driver_error=4`, `service_error=10`, `client_status=6/count=0`, sentinel неизменён, `faults=0`, освобождено 59 страниц.
- **Ограниченный DRQ timeout:** `boot-report.json.result=PASS`, образ SHA-256 `6f95889d7e5e9c5e53e7b2fee67ec5bff653409b8e13313293d34e391ff2a01d`; ATA status `208` (`BSY=1`, `DRQ=0`), ровно 10 000 опросов; QMP успешных/ошибочных завершённых чтений и записей не зафиксировал. Маршрут вернул `driver_error=4`, `service_error=10`, `client_status=6/count=0`, sentinel неизменён, `faults=0`, освобождено 59 страниц.
- В обоих прогонах QEMU 11.1.0, q35/TCG, UEFI, 128 МиБ, один CPU; fixture SHA-256 до/после неизменён: `4a6104adfcb0a033a312775179b2e5d8a8d599a3c1acf4e1e6cabdfcc370594f`.

Повторный PASS подтверждает только два профиля этапа 942. В частности, отсутствие завершения QMP в timeout-снимке не доказывает отмену операции устройства; ранее перечисленные границы SAFE-09 остаются.


## Финальная повторная приёмка актуального исходника — 2026-12-02

Оба профиля были собраны и приняты одним последовательным запуском host-приёмки. В процессе выявлены и исправлены три рассогласования: неверная булева ветка выбора маршрута `test_case=79`, несовпадающий номер timeout-режима сборщика/драйвера, а также устаревший критерий 10 000 опросов, не укладывавшийся в IPC-дедлайн ядра (максимум 100 тиков). Текущий bounded ATA polling — 64 чтения; IPC остаётся в штатном пределе 100 тиков.

| Профиль | Образ SHA-256 | QEMU | Результат |
|---|---|---|---|
| EIO | `c6970b9104a1ca674f61a358e73a8bde614677ee33dbff08cb77ce177ac33d76` | `TEMP/stage942-accepted-20261202-ata-io-error/` | PASS, raw status 65 (`ERR=1`, `DF=0`), QMP completed reads=0 / failed reads=1 / bytes=0 / writes=0 |
| Timeout | `ee9eb7d2cbffd0614ca497c828d2ba3c982fc840b9dc4550e485c24cc67db339` | `TEMP/stage942-accepted-20261202-ata-timeout/` | PASS, raw status 208 (`BSY=1`, `DRQ=0`), 64 polls; SRST assert/hold/release=0, post-reset status=80 after 1 poll, channel READY |

В обоих профилях CPL3 driver → service → client вернули `4 → 10 → FAILED/status=6/count=0`; sentinel буфера неизменён, mappings/detach/unmap/release завершились с `0`, 3 компонента, faults=0, освобождено 60 страниц. QMP не увидел завершённых чтений/записей или прочитанных байтов; задержанный backend завершился одним failed read после recovery. Fixture SHA-256 до/после совпал: `4a6104adfcb0a033a312775179b2e5d8a8d599a3c1acf4e1e6cabdfcc370594f`.

QEMU 11.1.0, q35/TCG, UEFI, 128 МиБ, один CPU. Это закрывает заявленную приёмку этапа 942 на двух QEMU-профилях. Физическое прекращение команды накопителя, отдельный DF-профиль, wall-clock timeout, физический диск и общая K8-регрессия не подтверждены; SAFE-09 остаётся открыт. Полные логи хранятся в `work/stage942-accepted-ata-io-error-{build,qemu}.log` и `work/stage942-accepted-ata-timeout-{build,qemu}.log`.
