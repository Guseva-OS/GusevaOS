# Этап 584 — SAFE-05: syscall 54 отклоняет hole первой PTE

**Дата:** 22 ноября 2026 года  
**Статус:** PASS в целевом профиле QEMU `ожидание-многих`; SAFE-05 остаётся открытым.

## Цель

Проверить начало диапазона входного списка syscall 54 в гостевом CPL3-сценарии. Этап 583 проверил отсутствующую вторую PTE; здесь тот же список начинается по адресу `34360823792` (страница 264, offset 4080), и ожидается `IPC_BAD_POINTER`, если отсутствует первая PTE. После remap вызов должен принять полный 32-байтовый диапазон и вернуть `IPC_EMPTY` при нулевом тайм-ауте.

## Изменения

- Расширен существующий CPL3/QEMU профиль `ожидание-многих`: первая динамическая PTE снимается до syscall 54 и затем восстанавливается.
- Сохранён предыдущий сценарий с hole второй PTE. Теперь оба конца cross-PTE диапазона отдельно проверяются до валидного повтора.
- Host-приёмка требует отдельный маркер первого PTE и сохраняет результат в `platform-report.json`.
- Syscall ABI, реализация ядра и полномочия не изменялись.

## Приёмка

- `py -X utf8 -m py_compile tools/host/platform_check.py` — PASS.
- `py -X utf8 tools/host/build.py --out TEMP/stage584-safe05-wait-any-first-hole --platform-case ожидание-многих` — PASS.
- `py -X utf8 tests/kernel/test_boot.py --build TEMP/stage584-safe05-wait-any-first-hole --timeout 50` — PASS, QEMU 11.1.0/q35/TCG/128 МиБ/1 CPU.
- `platform-report.json` подтверждает обе проверки: first-PTE-hole=`IPC_BAD_POINTER`; second-PTE-hole=`IPC_BAD_POINTER`; после восстановления каждой PTE валидный список возвращает `IPC_EMPTY`.
- Два компонента завершены; возвращена 51 страница; faults=0; остаточные capabilities, IPC-запросы, device leases и object references=0. Образ SHA-256: `bd39773a0f4402839a19dfd2b5b2543f1b1cffff95afa3eb6cc6ea13afe006e1`.

## Границы

Проверен один UP/QEMU профиль. Это не доказывает SMP-безопасность, конкурентную стабильность отображений или полную K8-регрессию. SAFE-05 остаётся открытым.

Предэтапный Office Git snapshot: `e889ff9d219be95ad420ccf33a9350a7b12eaccc` (`584 — SAFE-05 syscall54 guest first-PTE-hole`). Сборочный вывод и журнал QEMU сохранены в `TEMP/stage584-safe05-wait-any-first-hole` и `TEMP/stage584-qemu-r1.log`.

## Файлы этапа

| Файл | Назначение | Строки / изменение |
|---|---|---:|
| `src/drivers/platform_device.gsl` | Гостевые тесты hole первой и второй PTE, remap и очистка | 1 082; +21 / −11 |
| `tools/host/platform_check.py` | Требование маркера и машинная запись результата первого PTE | 4 095; +11 / −0 |
| `docs/roadmap/KERNEL_CHECKLIST.md` | Текущая точка и индекс этапов | 858; +3 / −2 |
| `docs/roadmap/KERNEL_ROADMAP.md` | Сводка текущего этапа | 1; +1 / −1 |
| `CHANGELOG.md` | Хронология этапа | 3 765; +6 / −0 |
| `docs/stages/KERNEL_STAGE_584.md` | Протокол этапа | создан; 46 строк |
| `docs/reports/control-center/SAFE-05-SYSCALL54-FIRST-PTE-HOLE-584.md` | Отчёт истории карточки Control Center | создан; 32 строки |
| `TEMP/stage584-safe05-wait-any-first-hole/` | Выход QEMU-сборки и отчёты | 86 файлов; 35 944 693 байта |
| `TEMP/stage584-source-snapshot/` | Замороженные копии исходников и документов из Office snapshot перед этапом 585 | 8 файлов; см. manifest |
| `TEMP/stage584-artifact-manifest.tsv` | Контрольные суммы артефактов | 97 строк, создан |

Предэтапный backup этапа 584: `e889ff9d219be95ad420ccf33a9350a7b12eaccc`. Результат этапа включён в Office snapshot перед следующей работой; зафиксированные копии исходников и документов перечислены в manifest.
