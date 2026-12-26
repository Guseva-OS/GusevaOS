# Этап 501 — SAFE-04: syscall 76 отклоняет незарезервированный диапазон

**Дата:** 21 ноября 2026 года  
**Статус:** адресная CPL3/QEMU-приёмка PASS; SAFE-04 остаётся в работе.

## Результат

Профиль `heap-integrity` проверяет syscall 76 напрямую из CPL3. Компонент запросил подготовку одной страницы с индексом 200000: адрес находится в разрешённом пользовательском виртуальном окне, но страница не входит в резерв компонента. Ядро вернуло `IPC_DENIED`. Снимки syscall 37 до и после показали по 9 отображённых страниц; живой расход кучи по syscall 44 остался 0. Ошибка компонента — 0, маркер полного сценария сохранён.

Проверка не ограничивается кодом возврата: host-приёмка читает результат гостевого теста из сохранённой CPL3 data page и сверяет отказ, оба снимка, расход кучи, код завершения и маркер. До этого этапа `heap-integrity` не входил в исключение устаревшей проверки live page-table chain; поскольку профиль штатно завершает компонент и освобождает таблицы, host-проверка ошибочно падала. Исключение добавлено только для этого завершающегося профиля; общая сверка возврата страниц и остаточных ресурсов сохранена.

## Проверка

- Предэтапный Office Git backup: `e99cb1469b831eff0850cadff7cb849a3d351d0e`, ветка `office/backup/stage-snapshots`, метка `501 SAFE-04 syscall 76 rejects unreserved page range`.
- Сборка: `python -X utf8 tools/host/build.py --out TEMP/stage501-safe04-syscall76-unreserved --platform-case heap-integrity` — PASS.
- QEMU: `python -X utf8 tools/host/test_boot.py --build TEMP/stage501-safe04-syscall76-unreserved --ram 128 --timeout 90` — PASS; QEMU 11.1.0, q35/TCG, UEFI, 128 МиБ, 1 CPU.
- Syscall 76: страница 200000, результат `IPC_DENIED`; отображённые страницы `9 → 9`; живой расход кучи `0 → 0`; оба memory snapshot вернули 448 байт.
- Компоненты: запущено 1, завершено штатно; возвращено 24 страницы; faults — 0; остаточные capabilities, IPC requests, device leases, object references — 0.
- EFI SHA-256: `2b68bb369baed788f520c3961031b89411ad5959d28b249c64aeaa369ed26029`.
- Образ SHA-256: `591e54d858b5e98ca312d4ea5f4a0c363d62bd7017d3165229cd647d6747310c`.
- Машинный отчёт: `TEMP/stage501-safe04-syscall76-unreserved/platform-report.json`; журнал QEMU: `TEMP/stage501-safe04-syscall76-unreserved/boot.log`.

## Границы

Это один адресный отказ syscall 76 на одном CPU. Проверка не закрывает все ветви syscall 76, конкурентное изменение PTE, SMP, полную регрессию K8 или SAFE-04 целиком. ABI и обработчик ядра не менялись.

## Файлы

| Файл | Изменение | Строки |
|---|---|---:|
| `src/drivers/platform_heap_integrity.gsl` | проверка syscall 76 и неизменности состояния | 673, `+24/−0` |
| `tools/host/platform_check.py` | результат гостевой проверки и профиль после очистки таблиц | 3657, `+32/−2` |
| `CHANGELOG.md` | запись этапа | 3245, `+6/−0` |
| `docs/roadmap/KERNEL_ROADMAP.md` | текущая точка | 336, `+1/−1` |
| `docs/roadmap/KERNEL_CHECKLIST.md` | статус SAFE-04 и индекс этапов | 761, `+3/−2` |
| `docs/stages/KERNEL_STAGE_501.md` | создан отчёт этапа | 39 |
| `docs/reports/control-center/SAFE-04-SYSCALL76-UNRESERVED-501.md` | создан отчёт Центра | 19 |

Артефакты проверки: `TEMP/stage501-safe04-syscall76-unreserved/platform-report.json` — 44 строки / 908 байт; `boot.log` — 143 строки / 7038 байт.
