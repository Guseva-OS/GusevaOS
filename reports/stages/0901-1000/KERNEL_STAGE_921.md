# Этап 921 — SAFE-09: сквозной CPL3-маршрут блочного чтения

**Статус:** PASS для одного read-only запроса LBA 2/count 1 через три независимых CPL3-компонента. SAFE-09 остаётся открыт.

## Результат

- К отдельному сценарию добавлены три участника: CPL3-клиент, отдельная CPL3-служба блочного устройства и отдельный CPL3 ATA PIO-драйвер. Сборка профиля `blk-route` выбирает отдельные GUP-пакеты и права; ядро предоставляет им общие IPC, shared-page и device lease механизмы.
- Клиент передал BLK-01 запрос службе; служба проверила запрос, передала его драйверу; драйвер прочитал LBA 2 из QEMU ATA-носителя, передал 512 байт по обратной цепочке и выставил результат. Гостевой журнал содержит `ATA_PIO_READ_PASS` и `BLK_ROUTE_PASS`; QEMU подтвердил 512 B read, 0 write operations/bytes, неизменный SHA-256 тестового носителя.
- После ответа компоненты отозвали/закрыли свои handles и завершились. QEMU отчёт: 3 компонента, faults=0, 57 освобождённых страниц; PMM bitmap сверён с картой UEFI: 18 859 страниц всего, 18 855 свободны, 4 живые; allocation failures=0. Остаточные capabilities, requests, device leases и object references — 0.

## Проверка

- Предэтапный Office Git snapshot: `5908fe8cbc6a9aa0ef1ac14715a7309f89811da1`.
- Сборка: `python -X utf8 tools/host/build.py --platform-case blk-route --out TEMP/stage921-blk-route-build-r21` — PASS.
- QEMU: `python -X utf8 tools/host/qemu_acceptance.py --build TEMP/stage921-blk-route-build-r21 --timeout 20` — PASS, QEMU 11.1.0, q35/TCG, UP/128 MiB; гостевой CPU завершил сценарий halt. Образ SHA-256: `6eaaa6029776ffc585510eda56c760fba6522d27f99f79c3d42086bfe5abd5b2`.
- QEMU ATA fixture SHA-256 до/после: `ba4eac7918bf283a81778566c083364bc925c50da476d263d8eab126aaa02817`.

## Границы

Подтверждён только штатный одиночный read-only маршрут в QEMU. Не проверены отмена и тайм-аут запроса, аппаратная ошибка устройства, завершение владельца на каждом участке, физический ATA/SATA, файловая система, полная K8-регрессия, SMP и произвольная работа приложений с файлами. Этап не закрывает SAFE-09.

## Файлы этапа

- Созданы: `src/apps/blk01_клиент_маршрута.gsl` (57 строк), `src/services/blk01_служба_блоков.gsl` (88 строк), этот отчёт (26 строк), `docs/reports/control-center/SAFE-09-BLK-ROUTE-921.md` (3 строки).
- Изменены относительно предэтапного snapshot: `src/drivers/platform_device.gsl` (+44/−5 строк), `src/kernel/arch/x86_64/platform_codegen.py` (+2/−2), `src/kernel/core/platform_acceptance.gsl` (+30/−5), `src/kernel/core/platform_runtime.gsl` (+2/−0), `tools/host/build_impl.py` (+13/−3), `tools/host/platform_check.py` (+27/−3), `tools/host/qemu_acceptance.py` (+10/−6), `docs/architecture/BLOCK_DEVICE_CONTRACT.md` (+3/−3), `docs/roadmap/KERNEL_ROADMAP.md` (+1/−0), `docs/roadmap/KERNEL_CHECKLIST.md` (+1/−0), `CHANGELOG.md` (+6/−0).
- Сборка и отчёты проверки находятся в `TEMP/stage921-blk-route-build-r21`: 104 файла, 42 996 029 байт суммарно. В том числе `BOOTX64.EFI` (1 752 064 байта), `guseva-p0.img` (17 825 792 байта), `boot.log` (14 117 байт), `boot-report.json` (36 541 байт), `platform-report.json` (791 байт), `pmm-report.json` (460 байт), снимки гостевых страниц и промежуточные объекты. Это локальные диагностические артефакты, не исходники ОС.
