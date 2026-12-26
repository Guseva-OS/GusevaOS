# Этап 912 — SAFE-09: 16-битный Port I/O для будущего ATA PIO

**Статус:** ограниченный PASS — 16-bit I/O подтверждён гостевой QEMU-проверкой. SAFE-09 остаётся открытым: драйвера блочного устройства и LBA API ещё нет.

## Реализация

- GSL compiler/runtime получил kernel-only `port_input16`/`port_output16` (`inw`/`outw`) с ограничением адреса до `0xfffe` и значения записи до `0xffff`; host mock читает/записывает два соседних байта.
- CPL3 syscall 99/100 читают/пишут u16 только после проверки ядром живого owner-bound Port lease на весь диапазон шириной 2 байта. Существующая PCI config I/O port blacklist сохраняется.
- Guest acceptance проверяет успешные read/write, чужие handles, crossing границы lease и значение записи `65536`; приёмка выдаёт `P16PASS` только после успешных assertions.
- Port acceptance fixture расширена до двух байтов; соседние 8-bit boundary tests обновлены.

## Подтверждение

- `python -X utf8 -m unittest tests.compiler.test_ports -v` — 7/7 PASS.
- `python -X utf8 tools/host/build.py --platform-case ожидание-многих --out TEMP/stage912-port16-waitmany` — build success, image SHA-256 `9c5454cb4f0753580de847344baf652fc131fdd0f82286d7aca0884ff3b14581`.
- `python -X utf8 tools/host/qemu_acceptance.py --build TEMP/stage912-port16-waitmany --timeout 120` — PASS, QEMU 11.1.0, q35/TCG, UP/128 MiB. `TEMP/stage912-port16-waitmany/boot.log` содержит `P16PASS`, а также `PLATFORM: faults=0`; `platform-report.json` подтверждает 2 компонента, 52 освобождённые страницы, 0 live capabilities/requests/device leases/object references.
- Дополнительная стандартная desktop-сборка/загрузка также прошла, но сама по себе не считалась приёмкой новых syscall.

## Границы этапа

Это только 16-bit port-I/O механизм. Он не реализует ATA driver, block request/completion ABI, диск, LBA/file API или файловую систему. Доступ ограничивается выданным capability, но конкретные ATA register semantics и безопасный lifecycle контроллера остаются будущими задачами SAFE-09.

Pre-stage Office snapshot: `a49500c5fa24de06af383732b3ce746a687c5f99`.
