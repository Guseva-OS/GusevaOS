# Этап 608 — FAIL-03: сквозная приёмка supervisor/recovery на UP-ядре

**Дата:** 22 ноября 2026 года  
**Карточка Control Center:** `FAIL-03-UP-RECOVERY-608`  
**Предэтапный Office Git backup:** `9efe542d6330c7dde06dfade577f58b0e4c1a967`  
**Статус:** критерий FAIL-03 принят для указанного UP/QEMU-контракта.

## Результат

Связаны в единую проверку три причины завершения службы (page fault, штатный выход и повторный отказ до лимита), повторный запуск с новым поколением идентификатора, сохранение живого клиента, отказ старому IPC handle, граф зависимостей загрузки и очистка ресурсов после завершения. После восстановления независимый диагностический компонент продолжил выполнение; лимит повторов остановил дальнейшие запуски после двух стартов.

Профиль графа загрузки проверил манифест, в котором зависимая запись расположена раньше зависимости: служба-зависимость получила READY первой, затем запустился зависимый компонент. Цикл и повторное завершение отклонены. Все три CPL3-компонента завершены и собраны повторно.

## Проверки

| Проверка | Результат |
|---|---|
| QEMU `--supervisor-case recover` | PASS: fault vector 14/error 20, 2 старта/1 перезапуск, клиент и супервизор завершились, старый handle отвергнут |
| QEMU `--supervisor-case exit-recover` | PASS: штатное завершение службы и 2 старта/1 перезапуск |
| QEMU `--supervisor-case restart-limit` | PASS: 2 последовательных fault, лимит повторов остановил третий запуск |
| QEMU `--platform-case порядок-загрузки` | PASS: dependency graph и READY handshakes, 3 компонента, 42 страницы освобождены |
| Нативный supervisor | PASS: bundle, роли, поколения, backoff/limit, stale token, память и cleanup |
| Нативный platform capture | PASS: 4 проверки отчёта и ledger |
| Нативный resource check | PASS: полномочия, квоты, rollback, reserved replies и cleanup |

Среда гостевых прогонов: QEMU 11.1, q35/TCG, UEFI, 128 МиБ, 1 CPU. Подробные хеши и машинные отчёты находятся в `TEMP/stage608-fail03/` и перечислены в `TEMP/stage608-fail03/stage608-artifacts.json`.

В четырёх целевых образах освобождены 40/40 страниц для supervisor-профилей и 42/42 для графа запуска; живые capability, IPC requests и device leases — 0. Faults: `recover` 1 ожидаемый, `exit-recover` 0, `restart-limit` 2 ожидаемых, graph 0.

## Граница и открытое наблюдение

Этап закрывает только критерий FAIL-03 в проверенном UP/QEMU-профиле. Это не SMP, аппаратная приёмка или полный длительный soak.

Дополнительный legacy smoke `build.py --user-fault none` не прошёл: guest вывел `PROCESS: syscall checks failed`. Этот старый standalone process-профиль не использовался как доказательство FAIL-03 и не записывается как PASS; его актуальность относительно общего runtime и syscall ABI требует отдельной проверки.

## Изменённые файлы

Строки добавлены/удалены относительно предэтапного снимка `9efe542d6330c7dde06dfade577f58b0e4c1a967`; изменения из более ранних этапов не включены.

| Файл | Назначение | Строки +/− |
|---|---|---:|
| `src/kernel/core/kernel.gsl` | Совместимое отображение страницы данных standalone process-профиля | +3 / −0 |
| `src/services/managed_client.gsl` | Адреса текущего CPL3 data ABI в клиенте | +40 / −40 |
| `src/services/managed_service.gsl` | Адреса текущего CPL3 data ABI в тестовой службе | +9 / −9 |
| `src/services/supervisor.gsl` | Адреса текущего CPL3 data ABI в supervisor | +24 / −24 |
| `src/services/управляемый_IPC_проверки.gsl` | Компактные общие проверки supervisor-пакетов; новый файл, 33 строки | +33 / −0 |
| `tools/host/app_build.py` | Сборка компактного runtime пакетов supervisor-профиля | +15 / −3 |
| `tools/host/platform_check.py` | Точная приёмка графа загрузки и учёта освобождения | +61 / −3 |
| `tools/host/process_check.py` | Проверка дополнительного user mapping | +1 / −0 |
| `tools/host/resource_check.py` | Ожидаемая квота страниц приведена к текущему контракту | +1 / −1 |
| `tools/host/supervisor_check.py` | Проверка дополнительного user mapping | +1 / −0 |
| `docs/roadmap/KERNEL_CHECKLIST.md` | Статус FAIL-03 и ссылка на доказательства | +1 / −1 |
| `docs/roadmap/KERNEL_ROADMAP.md` | Актуальный рубеж после этапа 608 | +1 / −1 |
| `CHANGELOG.md` | История завершённого этапа и отметка о superseded попытке SAFE-05 | +7 / −2 |
| `docs/stages/KERNEL_STAGE_608.md` | Этот отчёт; новый файл | число строк указано в manifest |
| `docs/reports/control-center/FAIL-03-UP-RECOVERY-608.md` | Итог карточки Центра разработки; новый файл | число строк указано в manifest |
| `TEMP/stage608-fail03/stage608-artifacts.json` | Хеши образов/отчётов и инвентаризация текстовых логов четырёх QEMU-прогонов | 24 артефакта |

Строки отчётов и фактические хеши после записи сверены в manifest. Образы, журналы и build reports оставлены в `TEMP/stage608-fail03/`; удаление временных файлов не выполнялось.
