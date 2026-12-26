# Этап 971 — SAFE-09 / BLK-01: WRITE и FLUSH timeout с bounded SRST

**Результат: ограниченная UP/QEMU-приёмка PASS; SAFE-09 остаётся открытым.** Один этап объединяет связанные сценарии WRITE timeout и FLUSH timeout; отдельные номера этапов для вариантов не создавались.

## Критерий

После превышения гостевого срока ATA WRITE/FLUSH-драйвер должен вернуть отдельный код timeout, выполнить ограниченную попытку SRST, сохранить честный статус канала, вернуть BLK `FAILED/count=0`, не публиковать частичные данные клиенту и освободить ресурсы. Timeout не отменяет уже переданную устройству запись и не подтверждает её откат или долговременную сохранность.

## Изменения

- `src/drivers/platform_device.gsl`: ожидания WRITE/FLUSH ограничены 64 опросами (вместо 10 000, которые превышали срок IPC-билета); timeout отдельно отмечается кодом 13 и вызывает существующее bounded SRST-восстановление. ERR/DF остаются отдельными отказами.
- `tools/host/build_impl.py`, `tools/host/qemu_acceptance.py`, `tools/host/platform_check.py`, `src/kernel/core/platform_acceptance.gsl`: добавлены парные WRITE/FLUSH timeout-профили, задержанные QEMU backends и проверки гостевого исхода, QMP-счётчиков и очистки.
- `src/services/fs01_файловая_служба.gsl`: тестовые WRITE-профили направляются через ожидаемую write/readback-ветку, а не в FAT read-only проверку.

## Приёмка

| Сценарий | Гостевой результат | QEMU/QMP и ресурсы |
|---|---|---|
| WRITE timeout | `BLK_ROUTE_ATA_WRITE_TIMEOUT_PASS`; WRITE выдана, FLUSH не достигнут; ATA code=13, raw status=208 (`BSY|DRQ`), reset ready=1; клиент FAILED/status=6/count=0, буфер неизменён; write outcome indeterminate | QEMU 11.1 q35/TCG, UEFI, 128 MiB, 1 CPU; acceptance PASS; 4 CPL3 компонента, 80 страниц возвращено, faults=0. Временный QEMU overlay; результат не означает физическую отмену команды |
| FLUSH timeout | `BLK_ROUTE_ATA_FLUSH_TIMEOUT_PASS`; WRITE выдана и FLUSH предпринят; ATA code=13, raw status=192 (`BSY`), reset ready=1; клиент FAILED/status=6/count=0, буфер неизменён; durability unconfirmed | QEMU acceptance PASS; QMP: 1 write/512 B, 0 read; overlay hash до `4a6104adfcb0a033a312775179b2e5d8a8d599a3c1acf4e1e6cabdfcc370594f`, после `1ce8648941d72a95cd412f1940f272cea9e9d79da3151bed95a138c2071733d5`; 4 компонента, 80 страниц возвращено, faults=0 |

Сборка FLUSH timeout: `python tools/host/build.py --out TEMP/stage971-flush-timeout-r1 --platform-case blk-route --blk-request-count 1 --blk-request-lba 10 --blk-flush-timeout-test`; образ SHA-256 `eb655caa247531f447ba0697ec770571bcc3b003caa09e1b2801dbef4777ec1a`. QEMU: `python tools/host/qemu_acceptance.py --build TEMP/stage971-flush-timeout-r1 --timeout 90` — exit 0, `result=PASS`. Подробный результат сохранён в `TEMP/stage971-flush-timeout-r1/boot-report.json` и `boot.log`.

WRITE timeout повторно PASS на образе `TEMP/stage971-write-timeout-r3`, SHA-256 `3a7ff64962c064612797588cde56bec8841e00b1d49f6a420d14c6f4a1ae8230`.

## Границы

Это контролируемые задержки QEMU snapshot overlay, не физический диск. В частности, отсутствие подтверждённого FLUSH означает неопределённую долговременную сохранность уже выданной записи. Не доказаны отмена in-flight ATA-команды, power-loss recovery, crash consistency, реальное устройство и полная K8-регрессия. Публичный BLK API остаётся read-only; SAFE-09 не закрыт.

Предэтапный резерв Office Git: `5a97e2e86d97747330fdf3e4101936b52cf802f2`.
