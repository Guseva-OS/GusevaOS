# Этап 976 — SAFE-09 / BLK-01: отказ read-back после неопределённой ATA WRITE

**Результат: PASS в ограниченной UP/QEMU-приёмке. SAFE-09 остаётся открыт.** Этап закрывает отдельную отказную ветку восстановления после WRITE EIO одним сквозным гостевым профилем.

## Критерий

После WRITE-side EIO драйвер выполняет один read-back. Если read-back также возвращает EIO, система сохраняет fail-closed результат: клиент получает FAILED/status=6/count=0, его исходный буфер не меняется, новая WRITE не отправляется, FLUSH не запускается, latch неопределённой записи остаётся установленным. IPC и ресурсы очищаются без fault.

## Изменения

- `tools/host/build_impl.py`: добавлен отдельный профиль `--blk-recovery-readback-error-test`, с проверкой допустимой комбинации параметров и отдельным mode ID.
- `src/drivers/platform_device.gsl`: добавлено распознавание именно ошибочного read-back и отдельный гостевой маркер `ATA_WRITE_UNCERTAIN_READBACK_ERROR_PASS`; сравнение payload выполняется только при успешном чтении.
- `src/services/fs01_файловая_служба.gsl`: профиль сопоставляет неуспешный read-back с ожидаемым ошибочным исходом клиента.
- `tools/host/qemu_acceptance.py`: QEMU `blkdebug` правила связывают однократные WRITE EIO и следующий read-back EIO; приёмка сверяет QMP-счётчики и неизменность fixture.
- `tools/host/platform_check.py`: гостевой результат проверяется без ожидания диагностических строк, которые recovery-ветка не печатает; критерий опирается на её фактический итог и общую очистку.

## Приёмка

Сборка: `python tools/host/build.py --platform-case blk-route --blk-write-error-test --blk-write-recovery-test --blk-recovery-readback-error-test --blk-request-count 1 --blk-request-lba 10 --blk-repeat-requests 1 --out TEMP/stage976-readback-eio`.

QEMU: `python tools/host/qemu_acceptance.py --build TEMP/stage976-readback-eio --timeout 40`.

QEMU 11.1.0, q35/TCG, UEFI, один CPU, 128 MiB. Сборка и приёмка завершились с кодом 0. Гостевой маркер: `ATA_WRITE_UNCERTAIN_READBACK_ERROR_PASS`; клиент — FAILED/status=6/count=0, входной буфер unchanged, служба вернула error=10. Запущено 4 CPL3-компонента, освобождена 81 страница, `faults=0`.

QMP подтвердил: failed WRITE = 1; успешные WRITE operations/bytes = 0/0; failed read-back = 1; успешные read operations/bytes = 0/0; FLUSH operations = 0; failed FLUSH = 0. SHA-256 исходного disposable fixture до и после совпал: `4a6104adfcb0a033a312775179b2e5d8a8d599a3c1acf4e1e6cabdfcc370594f`. SHA-256 образа: `360bf8ff097f825ea0e7c31b60be767917c2440f78e90c0d8041bd13d6a34db8`.

Машинный отчёт: `TEMP/stage976-readback-eio/boot-report.json`; журналы: `work/stage976-build.log`, `work/stage976-qemu.log`.

## Файлы и объём

Созданы отчёты: `docs/stages/KERNEL_STAGE_976.md` — 39 строк; `docs/reports/control-center/SAFE-09-BLK-READBACK-EIO-976.md` — 11 строк.

Изменены относительно предэтапного резерва: `src/drivers/platform_device.gsl` (+9/−4 строки); `src/services/fs01_файловая_служба.gsl` (+1/−1); `tools/host/build_impl.py` (+10/−3); `tools/host/qemu_acceptance.py` (+34/−3); `tools/host/platform_check.py` (+9/−2). Также обновлены checklist, roadmap, block-device contract и changelog; запись этапа и автономная копия синхронизированы в Control Center.

## Границы

Это один test-only ATA PIO сектор на одном QEMU-устройстве и UP. Этап не открывает публичную файловую WRITE API, не подтверждает долговременную запись, recovery после перезапуска/потери питания, физический накопитель, конкурентных писателей или полную K8/SMP-регрессию. SAFE-09 остаётся активным.

Предэтапный резерв в Office Git: `41e07031481912cff930b247961410c1fc6dddf1` (branch `office/backup/stage-snapshots`).
