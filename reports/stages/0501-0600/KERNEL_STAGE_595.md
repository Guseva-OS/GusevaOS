# Этап 595 — SAFE-05: syscall 68 проверяет PTE всего GUP1-пакета

**Дата:** 22 ноября 2026 года  
**Статус:** PASS в CPL3/QEMU профиле `surface`; SAFE-05 остаётся открытым.

## Цель и результат

Проверить, что syscall 68 проверяет доступность всего диапазона байтов пакета до его разбора. CPL3-тест поместил 64-байтовый GUP1-пакет по адресу `reserve+4064`: первые 32 байта находятся в последней половине первой страницы, следующие 32 — во второй PTE. После снятия второй PTE вызов вернул `IPC_BAD_POINTER`; sentinel в первой странице сохранился. Затем тест восстановил PTE и повторил syscall с тем же читаемым, но некорректным пакетом. Вызов дошёл до форматного валидатора и вернул `IPC_BAD_MESSAGE`.

Результаты проверены host oracle по гостевым ячейкам: код отказа, адрес remap, sentinel, код форматной ошибки и нулевое слово второй PTE. Новый компонент не создан; в QEMU остался один компонент и один исходный запуск, faults=0. Возвращено 36 страниц; ledger возврата также равен 36, остаточных ресурсов нет.

## Приёмка

- Сборка: `py -X utf8 tools/host/build.py --out TEMP/stage595-safe05-syscall68-package-cross-pte --platform-case surface` — PASS.
- QEMU: `py -X utf8 tests/kernel/test_boot.py --build TEMP/stage595-safe05-syscall68-package-cross-pte --timeout 180` — PASS, QEMU 11.1/q35/TCG/UEFI/128 МиБ/1 CPU.
- `platform-report.json` содержит `safe05_syscall68_package_cross_pte_hole.result = PASS`: пропущенная PTE дала `IPC_BAD_POINTER`, remap успешен, повтор malformed-пакета дал `IPC_BAD_MESSAGE`, sentinel сохранён.
- Образ SHA-256: `d2c1948ffcfebc023661b1c45b0e090f8a86c824dd66b7bbffacf0944c21f988`.
- Счётчики: `components=1`, `spawned=1`, `faults=0`, `reported_reaped_pages=36`, `component_release_ledger_pages=36`, `remaining_component_resources=0`.

## Границы

Проверен один CPL3/QEMU профиль на одном CPU. Этап подтверждает проверку PTE-диапазона самого пакета и отказ до создания потомка в данном сценарии. Он не доказывает SMP, конкурентное изменение PTE или полную K8-регрессию. Код ядра и ABI не менялись: добавлены только гостевой acceptance-сценарий и host oracle.

Предэтапный Office backup: `f473bd95712c5374287c1fc3fc813a31f0e0f2ce` (`595 — SAFE-05 syscall 68: package cross-PTE PTE-hole`).

## Файлы этапа

| Файл | Назначение | Строки / изменение |
|---|---|---:|
| `src/drivers/platform_surface.gsl` | CPL3-сценарий missing-PTE, сохранения sentinel и повтора после remap | 944 строки; +32 / −0 |
| `tools/host/platform_check.py` | Host oracle и запись структурированного результата | 4 275 строк; +25 / −0 |
| `tests/kernel/test_boot.py` | QEMU runner; использован без изменений | без изменений |
| `docs/roadmap/KERNEL_CHECKLIST.md` | Текущая точка, счётчик отчётов и индекс этапов | 869 строк; +3 / −2 |
| `docs/roadmap/KERNEL_ROADMAP.md` | Сводка текущего состояния | 1 строка; +1 / −1 |
| `CHANGELOG.md` | История Stage 595 | 3 839 строк; +7 / −0 |
| `docs/stages/KERNEL_STAGE_595.md` | Полный протокол этапа | 42 строки; создан |
| `docs/reports/control-center/SAFE-05-SYSCALL68-PACKAGE-CROSS-PTE-595.md` | Краткий отчёт карточки Центра | 11 строк; создан |
| `TEMP/stage595-safe05-syscall68-package-cross-pte/` | Сборка и гостевые артефакты | 75 файлов; 35 859 131 байт |
| `TEMP/stage595-build.log`, `TEMP/stage595-qemu.log` | Полные журналы сборки и QEMU | 202 и 1 093 строки |
| `TEMP/stage595-source-snapshot/` | Снимок исходников и отчётности | включён в манифест |
| `TEMP/stage595-artifact-manifest.tsv` | Размеры и SHA-256 файлов этапа | включён в манифест |

