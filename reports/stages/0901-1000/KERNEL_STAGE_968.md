# Этап 968 — SAFE-09 / FS-01: сквозной WRITE → FLUSH → read-back

**Статус: PASS в ограниченном UP/QEMU-профиле.** Это проверка тестового пути блочного драйвера; публичный BLK-01 и файловая служба остаются read-only, SAFE-09 / FS-01 не закрываются.

## Результат

Один сквозной сценарий выполнил CPL3 client → CPL3 file service → CPL3 block service → CPL3 ATA driver: записал один 512-байтовый сектор на LBA 10, дождался завершения `WRITE SECTORS`, отправил ATA `FLUSH CACHE`, затем прочитал тот же сектор и проверил все 64 64-битных слова. LBA 10 выбран как scratch-сектор QEMU fixture, чтобы не менять проверяемые контрольные секторы и не ослаблять проверку их содержимого.

QEMU использовал snapshot overlay. QMP зафиксировал ровно 1 чтение/512 Б и 1 запись/512 Б. SHA-256 исходного fixture до и после одинаков: `4a6104adfcb0a033a312775179b2e5d8a8d599a3c1acf4e1e6cabdfcc370594f`. Гостевой маркер `BLK_ROUTE_WRITE_READBACK_PASS`; четыре компонента запущены и завершены, 86 страниц возвращено, `faults=0`, ядро дошло до `KERNEL: halt`.

## Приёмка

Предэтапный резерв Office Git создан и проверен до изменений: `0e27975a5ea81ec9dfb097819dea13b34bf698ca` (`backup/stage-snapshots`).

```powershell
python tools/host/build.py --platform-case blk-route --platform-count 4 --blk-request-count 1 --blk-request-lba 10 --blk-repeat-requests 2 --blk-write-readback-test --out TEMP/stage968-blk-write-readback
python tools/host/qemu_acceptance.py --build TEMP/stage968-blk-write-readback --timeout 40
```

Сборка и QEMU завершились кодом 0. QEMU 11.1.0, q35/TCG, UEFI, 128 МиБ, один CPU. EFI: 1 871 360 Б, SHA-256 `062107d8e7007cfa69c45317f830e04761f68f13e7026c85b2821436124bdb7d`. Образ: SHA-256 `419ed8f4eb84d29279a326b9d7a3f942247013614a12bcc3e25fe2ac592c6c66`.

## Изменения

- Добавлен отдельный флаг сборки `--blk-write-readback-test`; он задаёт тестовый сценарий и два обращения к одному LBA.
- CPL3-клиент заполняет страницу шаблоном, направляет WRITE, затем READ и сравнивает каждый qword. Блочная служба копирует данные в driver scratch для WRITE, а обратно клиенту публикует только результат READ.
- ATA-драйвер выполняет ограниченную LBA28 PIO-запись, ждёт окончания передачи, отправляет `FLUSH CACHE` и проверяет завершение. При штатном READ-сценарии остаются прежние проверки содержимого fixture.
- Host acceptance проверяет новый гостевой маркер, QMP bytes/operations и неизменность файла fixture; platform checker принимает этот отдельный маркер.

## Ограничения

Это один успешный UP/QEMU сценарий на snapshot overlay, не публичный дисковый ABI и не готовая запись пользовательских файлов. Не проверялись: отмена после передачи команды устройству, частичная/оборванная запись, ATA error/timeout на WRITE или FLUSH, crash recovery, долговременная сохранность на физическом накопителе, конкурирующие запросы, SMP и полная K8-регрессия. Эти гарантии должны быть определены до включения записи в публичный контракт.

## Отчётные файлы

- `docs/stages/KERNEL_STAGE_968.md` — отчёт этапа.
- `docs/reports/control-center/SAFE-09-FS01-WRITE-FLUSH-READBACK-968.md` — карточка результата для Control Center.
- `TEMP/stage968-blk-write-readback/build-report.json`, `boot-report.json`, `boot.log` — сборка и гостевые доказательства.
## Файлы и объём относительно предэтапного snapshot

- `src/services/fs01_файловая_служба.gsl` — +99/−8 строк: запись тестового шаблона, выбор WRITE→READ, проверка чтения обратно.
- `src/services/blk01_служба_блоков.gsl` — +45/−8 строк: передача операции драйверу и защищённое копирование буфера.
- `src/drivers/platform_device.gsl` — +83/−7 строк: PIO WRITE/FLUSH и обработка операции.
- `src/kernel/core/platform_acceptance.gsl` — +4/−4 строки: гостевой маркер и отказная диагностика.
- `tools/host/build_impl.py` — +9/−2 строки; `tools/host/qemu_acceptance.py` — +6/−4; `tools/host/platform_check.py` — +5/−2.
- `docs/architecture/BLOCK_DEVICE_CONTRACT.md` — +8 строк; `docs/roadmap/KERNEL_ROADMAP.md` — обновлена текущая точка; `docs/roadmap/KERNEL_CHECKLIST.md` — +1 строка; `CHANGELOG.md` — +5 строк.
- `docs/stages/KERNEL_STAGE_968.md` — этот отчёт — 47 строк; `docs/reports/control-center/SAFE-09-FS01-WRITE-FLUSH-READBACK-968.md` — отчёт карточки — 38 строк.
- `TEMP/stage968-blk-write-readback/` — 68 файлов сборки и QEMU. Ключевые текстовые доказательства: `build-report.json` (277 строк), `boot-report.json` (908), `boot.log` (554). Бинарные артефакты: `BOOTX64.EFI` — 1 871 360 Б; `guseva-p0.img` — 17 825 792 Б; `screen.png` — 29 656 Б; `screen.ppm` — 3 072 016 Б. Остальные файлы каталога — промежуточные компиляторные, memory/paging и UART/QEMU отчёты.