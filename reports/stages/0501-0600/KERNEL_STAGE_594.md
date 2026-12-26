# Этап 594 — SAFE-05: границы пакета syscall 68 из CPL3

**Дата:** 22 ноября 2026 года  
**Статус:** PASS в CPL3/QEMU профиле `surface`; SAFE-05 остаётся открытым.

## Цель и результат

Проверить границы `package` и `bytes` в полном GUP1-дескрипторе syscall 68. Все семь гостевых случаев завершились ожидаемым кодом: переполнение адреса `u64`, адрес ниже окна, диапазон за верхней границей и невыровненный адрес вернули `IPC_BAD_POINTER`; размер 63 и размер 1 061 952 вернули `IPC_BAD_MESSAGE`. Диапазон из 64 байт, заканчивающийся точно на верхней границе user window, прошёл проверку диапазона и дошёл до проверки формата GUP1 (`IPC_BAD_MESSAGE`). Ни один вызов не создал компонент.

## Приёмка

- Сборка: `py -X utf8 tools/host/build.py --out TEMP/stage594-safe05-syscall68-package-boundaries --platform-case surface` — PASS.
- QEMU: `py -X utf8 tests/kernel/test_boot.py --build TEMP/stage594-safe05-syscall68-package-boundaries --timeout 180` — PASS, QEMU 11.1/q35/TCG/UEFI/128 МиБ/1 CPU.
- Машинный отчёт `platform-report.json` содержит семь результатов Stage 594 и сверенные host acceptance значения.
- Один компонент, один исходный запуск, faults=0, возвращено 35 страниц; ledger возврата=35, остаточные resources=0.
- Образ SHA-256: `0682a4925016ce6dd13a61988662a795dc08e1b1f93a01fcf8800c8533d0f8dc`.
- Первая QEMU-приёмка выявила конфликт ячеек результата с более поздними surface-сценариями этапов 578–582. Маркеры перенесены на свободные смещения 2840–2888; повторные сборка и QEMU прошли. Это была ошибка тестового отчётного буфера, а не подтверждённый дефект ядра.

## Границы

Проверен один CPL3/QEMU профиль на 1 CPU. Этап не доказывает SMP, конкурентное изменение PTE или полную K8-регрессию. Изменены гостевой acceptance-сценарий и host oracle; ядро и ABI не менялись.

Предэтапный Office backup: `33995bce1673beec4924d8a631406c5e91ac9c21` (`594 — SAFE-05 syscall 68: границы пакета CPL3`).

## Файлы этапа

| Файл | Назначение | Строки / изменение |
|---|---|---:|
| `src/drivers/platform_surface.gsl` | Семь CPL3-сценариев границ syscall 68 | 912 строк; +56 / −0 |
| `tools/host/platform_check.py` | Oracle и JSON-приёмка результатов | 4250 строк; +35 / −0 |
| `tests/kernel/test_boot.py` | QEMU runner, без изменений | Использован без изменений |
| `docs/roadmap/KERNEL_CHECKLIST.md` | Текущая точка, Stage 594 и индекс | 868 строк; +3 / −2 |
| `docs/roadmap/KERNEL_ROADMAP.md` | Сводка текущего этапа | 1 строка; +1 / −1 |
| `CHANGELOG.md` | История Stage 594 | +7 строк |
| `docs/stages/KERNEL_STAGE_594.md` | Полный протокол этапа | создан; 41 строка |
| `docs/reports/control-center/SAFE-05-SYSCALL68-PACKAGE-BOUNDS-594.md` | Сводка для истории карточки | создан; 31 строка |
| `TEMP/stage594-safe05-syscall68-package-boundaries/` | QEMU-сборка и гостевые артефакты | 75 файлов; 35 850 530 байт |
| `TEMP/stage594-build.log`, `TEMP/stage594-qemu.log` | Журналы сборки и QEMU | 202 и 1068 строк |
| `TEMP/stage594-source-snapshot/` | Снимок файлов исходников и отчётности | 8 файлов; перечислены в манифесте |
| `TEMP/stage594-artifact-manifest.tsv` | Пути, размер и SHA-256 артефактов | 86 строк; 85 записей SHA-256 проверены |

