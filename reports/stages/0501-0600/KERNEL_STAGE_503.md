# Этап 503 — SAFE-04: syscall 76 ограничивает нулевой учёт heap

**Дата:** 21 ноября 2026 года  
**Статус:** адресная CPL3/QEMU-приёмка PASS; SAFE-04 остаётся в работе.

## Изменение

Syscall 76 раньше разрешал `bytes=0` для любой зарезервированной страницы. Это требовалось распределителю только для одной корневой страницы метаданных по адресу `34360819712`, но оставляло возможность отображать другие heap-страницы без списания heap-квоты.

Ядро теперь принимает нулевой учёт только для одной страницы по адресу корня heap. Для остальных адресов он возвращает `IPC_BAD_POINTER` до отображения. Путь инициализации распределителя сохранён; тест отказа PMM использует минимальный выровненный учётный размер 16 байт.

## Проверка

- Предэтапный Office Git backup: `ca75ebed919a040d850571eafc4d9c3ec6beb606`, ветка `office/backup/stage-snapshots`, метка `503 SAFE-04 syscall 76 zero-byte heap quota bypass`.
- Сборка: `python -X utf8 tools/host/build.py --out TEMP/stage503-safe04-syscall76-zero-charge --platform-case heap-integrity` — PASS.
- QEMU: `python -X utf8 tools/host/test_boot.py --build TEMP/stage503-safe04-syscall76-zero-charge --ram 128 --timeout 90` — PASS; QEMU 11.1.0, q35/TCG, UEFI, 128 МиБ, 1 CPU.
- CPL3 подтвердил отказ нулевого учёта на другой зарезервированной heap-странице: отображения 10/10, heap 0/0, снимки 448/448, код ошибки компонента 0.
- Сохранённые проверки этапов 501–502 прошли; компонент завершён, возвращено 25 страниц, faults и остаточные ресурсы — 0.
- EFI SHA-256: `0e00294e292374e6abbed69c99a0e7cd66d3f403087a3c06c417653a0a5ae65c`.
- Образ SHA-256: `a437331edca1e761a270b013d53a194bb84c1aa8767ffe2b7e8be6bf2a5256cd`.
- Машинные отчёты: `TEMP/stage503-safe04-syscall76-zero-charge/platform-report.json`, `boot-report.json`; журнал QEMU: `boot.log`.

## Границы

Это ограничение нулевого учёта одного syscall в одном CPL3/QEMU-профиле и на одном CPU. Разрешённый нулевой учёт корневой страницы остаётся исключением heap ABI; отдельный тест повторного mapping корня не добавлялся, поскольку профиль уже проверяет его штатную инициализацию распределителем. Этап не закрывает SAFE-04, SMP или полную регрессию K8.

## Файлы

| Файл | Изменение | Строки |
|---|---|---:|
| `src/kernel/core/platform_runtime.gsl` | ограничение zero-charge правилом root heap | 4327, `+2/−1` |
| `src/drivers/platform_heap_integrity.gsl` | CPL3-проверка и сохранение PMM-сценария | 733, `+24/−1` |
| `tools/host/platform_check.py` | сверка гостевого результата и отчёт | 3691, `+14/−0` |
| `CHANGELOG.md` | запись этапа | 3257, `+6/−0` |
| `docs/roadmap/KERNEL_ROADMAP.md` | актуальная точка | 336, `+1/−1` |
| `docs/roadmap/KERNEL_CHECKLIST.md` | статус SAFE-04 и индекс | 763, `+3/−2` |
| `docs/stages/KERNEL_STAGE_503.md` | отчёт этапа | 40 строк |
| `docs/reports/control-center/SAFE-04-SYSCALL76-ZERO-CHARGE-503.md` | отчёт Центра | 20 строк |

Артефакты: `platform-report.json` — 91 строк / 1837 байт; `boot.log` — 143 строк / 7048 байт; EFI — 1288704 байт; диск — 17825792 байт.
