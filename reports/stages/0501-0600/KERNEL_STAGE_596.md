# Этап 596 — SAFE-05: syscall 68 проверяет следующий чанк GUP1-пакета

**Дата:** 22 ноября 2026 года  
**Статус:** PASS в CPL3/QEMU профиле `surface`; SAFE-05 остаётся открытым.

## Цель и результат

Проверить цикл syscall 68, который разбивает большой пакет на участки не более 4096 байт и проверяет PTE каждого участка. Гостевой тест передал некорректный GUP1-буфер длиной 4097 байт. Первые 4096 байт были отображены, а PTE единственного байта последнего участка снята. Syscall вернул `IPC_BAD_POINTER`; контрольное значение в первой части не изменилось. После remap повторный вызов с тем же буфером дошёл до проверки формата и вернул `IPC_BAD_MESSAGE`. Это подтверждает, что проверка не останавливается после первого 4096-байтового участка.

Host oracle сверил ожидаемые коды, адрес remap, sentinel и нулевое слово восстановленной PTE. Потомок не создан; компоненты=1, исходных запусков=1, faults=0. Возвращено 38 страниц, ledger возврата равен 38, остаточных ресурсов нет.

## Приёмка

- Сборка: `py -X utf8 tools/host/build.py --out TEMP/stage596-safe05-syscall68-chunked-package --platform-case surface` — PASS.
- QEMU: `py -X utf8 tests/kernel/test_boot.py --build TEMP/stage596-safe05-syscall68-chunked-package --timeout 180` — PASS, QEMU 11.1/q35/TCG/UEFI/128 МиБ/1 CPU.
- `platform-report.json` содержит `safe05_syscall68_chunked_package_pte_hole.result = PASS`: 4096 байт первого чанка, один байт последнего; отсутствующая PTE дала `IPC_BAD_POINTER`, после remap получен `IPC_BAD_MESSAGE`.
- Образ SHA-256: `7a3d59c2d65c292d9e7f38033a846ad8baf7811ec688b3ed1d12dca9bce06767`.
- Счётчики: `components=1`, `spawned=1`, `faults=0`, `reported_reaped_pages=38`, `component_release_ledger_pages=38`, `remaining_component_resources=0`.

## Границы

Проверен один CPL3/QEMU профиль на одном CPU и одна отсутствующая PTE в последнем чанке. Этап проверяет цикл по чанкам для 4097 байт, но не всю верхнюю границу пакета 1 061 951 байт, SMP, конкурентное изменение PTE или полную K8-регрессию. Ядро и ABI не менялись; изменены гостевой тест и host oracle.

Предэтапный Office backup: `6805e79e723cbb52d35b611360ceaed6a891b5b8` (`596 — SAFE-05 syscall 68: многочанковая проверка пакета`).

## Файлы этапа

| Файл | Назначение | Строки / изменение |
|---|---|---:|
| `src/drivers/platform_surface.gsl` | CPL3-сценарий с PTE-дырой в последнем чанке пакета | 970 строк; +26 / −0 |
| `tools/host/platform_check.py` | Host oracle для результатов Stage 596 | 4 298 строк; +23 / −0 |
| `tests/kernel/test_boot.py` | QEMU runner; использован без изменений | без изменений |
| `docs/roadmap/KERNEL_CHECKLIST.md` | Текущая точка, счётчик отчётов и индекс этапов | 870 строк; +3 / −2 |
| `docs/roadmap/KERNEL_ROADMAP.md` | Текущая сводка этапа | 1 строка; обновлена |
| `CHANGELOG.md` | История Stage 596 | 3 845 строк; +6 / −0 |
| `docs/stages/KERNEL_STAGE_596.md` | Полный протокол этапа | 42 строки; создан |
| `docs/reports/control-center/SAFE-05-SYSCALL68-CHUNKED-PACKAGE-596.md` | Краткий отчёт карточки Центра | 9 строк; создан |
| `TEMP/stage596-safe05-syscall68-chunked-package/` | QEMU-сборка и гостевые артефакты | 75 файлов; 35 865 226 байт |
| `TEMP/stage596-build.log`, `TEMP/stage596-qemu.log` | Полные журналы сборки и QEMU | 202 и 1 116 строк |
| `TEMP/stage596-source-snapshot/` | Снимок исходников и отчётности | включён в манифест |
| `TEMP/stage596-artifact-manifest.tsv` | Пути, размеры и SHA-256 | включён в манифест |

