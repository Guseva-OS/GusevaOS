# Этап 946 — SAFE-09: ATA IDENTIFY, ёмкость и размер сектора

**Результат: ограниченный PASS на UP/QEMU.** Приёмка проверила реальный ответ ATA IDENTIFY гостевого CPL3-драйвера перед READ и сравнила capacity/sector size с QEMU fixture. SAFE-09 остаётся открытым.

## Реализация

- CPL3 ATA PIO-драйвер выполняет `IDENTIFY DEVICE` до `READ SECTORS`, ограниченно ждёт готовность и читает 256 слов ответа.
- Проверяет LBA, допустимую ёмкость LBA28, переполнение/границы запроса и логический сектор 512 байт. При недействительном или неподдерживаемом ответе READ не запускается.
- Фактические значения выводятся из гостя в UART/debugcon, а host acceptance разбирает их из журнала и сравнивает с ёмкостью и размером сектора QEMU-устройства.

## Проверка

Сборка:

```powershell
python tools/host/build.py --out TEMP/stage946-ata-identify-direct-qemu --platform-case ata-pio-read
```

Сборка прошла. Образ `TEMP/stage946-ata-identify-direct-qemu/guseva-p0.img`, SHA-256 `b69bd65f12993430a11eb79a12097525097e49121b927d5211c38541eaa0144d`.

QEMU:

```powershell
python tools/host/qemu_acceptance.py --build TEMP/stage946-ata-identify-direct-qemu --timeout 20
```

**PASS:** QEMU 11.1.0, q35/TCG, UEFI, 128 MiB, 1 CPU; гость остановился штатно. UART содержит `ATAID V=0000000000000001 C=0000000000000800 S=0000000000000200`, затем `ATA_IDENTIFY_PASS`, `ATA_PIO_READ_PASS` и `KERNEL: halt`. Приёмщик записал из гостевого ответа `valid=1`, `capacity_sectors=2048`, `logical_sector_bytes=512`; значения совпали с QEMU fixture. QMP подтвердил 1 чтение / 512 байт, 0 операций и байт записи, fixture hash не изменился. Образ SHA-256 указан выше.

Сквозной профиль `blk-route` в этой работе завершался timeout после `ATA_PIO_READ_PASS` и IPC-ответа, без `BLK_ROUTE_PASS`/`KERNEL: halt`. Он **не принят**; ограниченный PASS 946 основан на отдельном целевом профиле `ata-pio-read` и не объявляет полный маршрут client → service → driver принятым.

## Границы принятого результата

Принят только положительный IDENTIFY для QEMU IDE-устройства с LBA и сектором 512 байт перед одним READ. Отдельная QEMU-инъекция malformed/unsupported IDENTIFY и соответствующий нулевой-I/O отказ не выполнялись; fail-closed ветка проверена по исходнику, но не гостевым негативным сценарием. Также не проверялись физическое устройство, ATA write/FLUSH, файловая система, полная K8-регрессия или SMP. Обнаружение ёмкости драйвером пока не заменяет ограничение 2048 секторов в BLK-службе.

Предэтапный Office Git snapshot: `8dc758a8867fc9680ac7420bd194d46dc47fd2fa`.

## Изменённые и созданные файлы

Относительно предэтапного snapshot: `src/drivers/platform_device.gsl` +99/−10 строк; `tools/host/qemu_acceptance.py` +22 строки. `src/kernel/core/platform_acceptance.gsl` после проверки возвращён к содержимому предэтапного snapshot. Полные текущие размеры исходников: драйвер — 1 506 строк; QEMU acceptance — 7 335 строк.

Созданы: этот stage report и `docs/reports/control-center/SAFE-09-ATA-IDENTIFY-946.md`. Обновлены `docs/roadmap/KERNEL_CHECKLIST.md`, `docs/roadmap/KERNEL_ROADMAP.md` и `CHANGELOG.md`. Размеры отчётных файлов указываются в Control Center записи.
