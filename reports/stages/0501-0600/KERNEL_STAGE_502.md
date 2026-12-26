# Этап 502 — SAFE-04: границы аргументов syscall 76

**Дата:** 21 ноября 2026 года  
**Статус:** адресная CPL3/QEMU-приёмка PASS; SAFE-04 остаётся в работе.

## Результат

CPL3-профиль `heap-integrity` проверил шесть некорректных наборов аргументов syscall 76: ноль страниц, превышение лимита в 512 страниц, невыровненный размер, невыровненный адрес, старт за пользовательским окном и диапазон, пересекающий верхнюю границу окна. Все вызовы вернули `IPC_BAD_POINTER`.

Host-приёмка проверила значения из сохранённой гостевой страницы, а также снимки syscall 37 и учёт syscall 44 до и после серии. Число отображений осталось 10/10, расход кучи — 0/0; оба снимка — 448 байт. Ошибка компонента — 0. Предыдущая проверка этапа 501 на `IPC_DENIED` для незарезервированного адреса также сохранена в этом запуске.

## Проверка

- Предэтапный Office Git backup: `482fc831749cba42dc7988e161add40ea9915a39`, ветка `office/backup/stage-snapshots`, метка `502 SAFE-04 syscall 76 argument boundary acceptance`.
- Сборка: `python -X utf8 tools/host/build.py --out TEMP/stage502-safe04-syscall76-boundaries --platform-case heap-integrity` — PASS.
- QEMU: `python -X utf8 tools/host/test_boot.py --build TEMP/stage502-safe04-syscall76-boundaries --ram 128 --timeout 90` — PASS; QEMU 11.1.0, q35/TCG, UEFI, 128 МиБ, 1 CPU.
- Компонент завершён штатно; возвращено 25 страниц, faults и остаточные ресурсы — 0.
- EFI SHA-256: `b4894a48101e6dcf59b1d0014c470ef80a4589bef311fb16fc43fb431b0ee321`.
- Образ SHA-256: `5f7dae6f67e89dfd99671ac8da74191afefb7a04f9fea4958c7a2269d9a13fb6`.
- Машинный отчёт: `TEMP/stage502-safe04-syscall76-boundaries/platform-report.json`; журнал QEMU: `TEMP/stage502-safe04-syscall76-boundaries/boot.log`.

## Границы

Это проверка шести входных границ одного syscall в одном CPL3/QEMU-профиле и на одном CPU. Она не проверяет все ветви syscall 76, гонки отображений, SMP, полную регрессию K8 или SAFE-04 целиком. Код ядра и ABI не менялись; изменения добавляют гостевые и host-проверки.

## Файлы

| Файл | Изменение | Строки |
|---|---|---:|
| `src/drivers/platform_heap_integrity.gsl` | шесть отрицательных CPL3-вызовов и сверка состояния | 710, `+37/−0` |
| `tools/host/platform_check.py` | host-assertions и машинный результат | 3677, `+20/−0` |
| `CHANGELOG.md` | запись этапа | 3251, `+6/−0` |
| `docs/roadmap/KERNEL_ROADMAP.md` | актуальная точка | 336, `+1/−1` |
| `docs/roadmap/KERNEL_CHECKLIST.md` | статус SAFE-04 и индекс | 762, `+3/−2` |
| `docs/stages/KERNEL_STAGE_502.md` | отчёт этапа | 38 строк |
| `docs/reports/control-center/SAFE-04-SYSCALL76-BOUNDARIES-502.md` | отчёт Центра | 19 строк |

Артефакты: `platform-report.json` — 75 строк / 1544 байт; `boot.log` — 143 строк / 7048 байт; EFI — 1288192 байт; диск — 17825792 байт.
