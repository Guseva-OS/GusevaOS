# Этап 587 — SAFE-05: CPL3-проверка границ wait-any до чтения буфера

**Дата:** 22 ноября 2026 года  
**Статус:** PASS в целевом CPL3/QEMU профиле `ожидание-многих`; SAFE-05 остаётся открытым.

## Цель и результат

Проверить порядок предварительной валидации syscall 54 из пользовательского компонента на заведомо недоступном адресе `0`:

- `count=0`, `timeout=0` → `IPC_BAD_MESSAGE`;
- `count=5` при максимуме 4 → `IPC_BAD_MESSAGE`;
- допустимый `count=1`, но `timeout=101` при пределе 100 → `IPC_BAD_MESSAGE`;
- допустимые `count=1`, `timeout=100` доходят до проверки указателя и дают `IPC_BAD_POINTER`.

Тем самым гостевой сценарий отличает отказ проверки count/timeout от попытки читать пользовательский буфер. Пределы совпадают с native-проверкой этапа 550; этот этап добавляет CPL3/QEMU-подтверждение.

## Приёмка

- `py -X utf8 tools/host/build.py --out TEMP/stage587-safe05-wait-any-count-bounds-r2 --platform-case ожидание-многих` — PASS.
- `py -X utf8 tests/kernel/test_boot.py --build TEMP/stage587-safe05-wait-any-count-bounds-r2 --timeout 50` — PASS, QEMU 11.1.0/q35/TCG/128 МиБ/1 CPU.
- Host report подтвердил четыре ожидаемых результата; marker `SAFE05_WANY_COUNT_BOUNDS_PASS` проверен.
- В том же запуске повторно прошли count=4 cross-PTE, malformed запись, первая/вторая PTE-hole и очистка ресурсов.
- Два компонента завершены; возвращена 51 страница; faults=0; остаточные capabilities, requests, device leases и object references=0.
- Образ SHA-256: `235c9240db1b5531cdc3528eef36dbcea232af4d4cf2bc4cdbf4cc400391b812`.
- Артефакты и замороженные исходники перечислены в `TEMP/stage587-artifact-manifest.tsv`; 97 строк с заголовком, все размеры и SHA-256 проверены.

## Границы

Подтверждена только проверка syscall 54 в одном UP/QEMU профиле. Она не закрывает SMP, конкурентное изменение PTE или полную K8-регрессию. Ядро и ABI не менялись; SAFE-05 остаётся открытым.

Предэтапный Office snapshot: `ab926672c339e35793a3298829bbd4a515acf6ef` (`587 — SAFE-05 continuation after syscall54 max-count cross-PTE acceptance`).

## Файлы этапа

| Файл | Назначение | Строки / изменение |
|---|---|---:|
| `src/drivers/platform_device.gsl` | CPL3-фикстура count/timeout и marker | 1113 строк; +10 / −1 |
| `tools/host/platform_check.py` | Проверка marker и machine report | 4125 строк; +11 / −0 |
| `tests/kernel/test_boot.py` | Тест загрузки, использован без изменений | Включён в снимок исходников |
| `docs/roadmap/KERNEL_CHECKLIST.md` | Текущая точка, SAFE-05 и индекс этапов | 861 строка; +4 / −3 |
| `docs/roadmap/KERNEL_ROADMAP.md` | Сводка текущего этапа | 1 строка; +1 / −1 |
| `CHANGELOG.md` | Хронология этапов | 3784 строки; +6 / −0 |
| `docs/stages/KERNEL_STAGE_587.md` | Протокол этапа | создан; 49 строк |
| `docs/reports/control-center/SAFE-05-SYSCALL54-COUNT-BOUNDS-587.md` | Отчёт карточки Control Center | создан; 35 строк |
| `TEMP/stage587-safe05-wait-any-count-bounds-r2/` | QEMU сборка и гостевые отчёты | 86 файлов; 35 956 426 байт |
| `TEMP/stage587-build-r2.log`, `TEMP/stage587-qemu-r2.log` | Журналы сборки и QEMU | создано; 202 и 643 строки |
| `TEMP/stage587-source-snapshot/` | Замороженные исходники и документы | создано; 8 файлов, перечислены в manifest |
| `TEMP/stage587-artifact-manifest.tsv` | Пути, размеры и SHA-256 | создан; 97 строк; все 96 записей проверены |

