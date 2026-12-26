# Этап 624 — QA-04: актуальная регрессия диагностики, мыши и рабочего стола

**Дата:** 23 ноября 2026 года  
**Карточка Control Center:** `QA04-REGRESSION-624`  
**Предэтапный Office Git snapshot:** `6381e18906634fd604c3c38b4038fd157c39295b` (`backup/stage-snapshots`)  
**Результат:** QA-04 принят Codex в проверенной UP/QEMU-границе. Ядро, syscall ABI и IPC ABI не менялись.

## Проверки

| Проверка | Результат |
|---|---|
| `python -X utf8 tests/integration/test_kernel_observer.py` | PASS, 15/15; декодирование, сбор статистики и экспорт наблюдателя |
| Сборка `python -X utf8 tools/host/build.py --out TEMP/stage624-desktop --platform-case "рабочий-стол"` | PASS; свежий интерактивный образ, 9 начальных CPL3-компонентов; image SHA-256 `0d571f556c3e3a0d7393e7830f0750181d5efc1ed720f2ea8353118268f86cf6` |
| `python -X utf8 tests/integration/test_mouse_request_soak.py --build TEMP/stage624-desktop --packets 12` | PASS: 12 пакетов, 36/36 IRQ, IPC requests `2 → 0`, sampled peak 2, faults=0 |
| `python -X utf8 tools/host/qemu_acceptance.py --build TEMP/stage624-desktop --timeout 90 --тест-кликов-рабочего-стола` | PASS в QEMU 11.1.0, q35/TCG, UEFI, 128 МиБ, 1 vCPU: первый кадр 1280×800; Hub открыл терминал; владелец `65547` был живым и активным owner записи окна композитора; терминал закрылся; устойчивые кадры получены; остаток сцены — 0 пикселей вне области штатного уведомления; faults=0 |
| `python -X utf8 -m py_compile tools/host/qemu_acceptance.py` | PASS |

## Исправления host-приёмки

Первый QEMU прогон показал, что сценарий требовал увеличения desktop-счётчика фокуса при повторном щелчке по терминалу, который уже получил фокус при запуске. Это неверное ожидание: повторное назначение того же owner не обязано увеличивать счётчик. Предикат теперь сверяет ID запущенного терминала с активным CPL3-фокусом и owner его окна в реестре композитора.

Проверка восстановления сцены также сравнивала экран до запуска приложения с экраном после его закрытия. Область `790×20–1230×70` содержит штатное уведомление о запуске приложения и закономерно отличается. Она исключается из pixel diff; во всей остальной сцене после закрытия осталось 0 несовпадающих пикселей. Уведомление не классифицируется как остаток окна.

Начальные прогоны на `--platform-case mouse` и конечном `shell-input` не считаются результатом soak: первый образ предназначен для отдельной проверки драйвера, второй ограничен конечным числом IRQ. Приёмка повторена на штатном непрерывном интерактивном профиле `рабочий-стол`.

## Файлы этапа

| Файл | Строки | Назначение |
|---|---:|---|
| `tools/host/qemu_acceptance.py` | 3532 | Проверяет focus и принадлежность окна корректно, исключает область уведомления из сравнения восстановления |
| `docs/roadmap/KERNEL_CHECKLIST.md` | 893 | QA-04 закрыт с фактическими доказательствами; текущая точка обновлена |
| `docs/roadmap/KERNEL_ROADMAP.md` | 2 | Актуальная точка разработки и оставшийся scope FAIL-05 |
| `CHANGELOG.md` | 4026 | Запись этапа 624 |
| `docs/stages/KERNEL_STAGE_624.md` | 44 | Этот отчёт |
| `docs/reports/control-center/QA-04-UP-REGRESSION-624.md` | 9 | Краткий отчёт карточки |
| `TEMP/stage624-desktop/mouse-input-soak-report.json` | 10 | Машинный результат 12-пакетной серии |
| `TEMP/stage624-desktop/interactive-report.json` | 511 | Полный результат QEMU-клика, композиции и очистки |
| `TEMP/stage624-desktop/build-report.json` | 213 | Профиль и SHA-256 свежей сборки |

QEMU generated screenshots and logs are retained in `TEMP/stage624-desktop/` alongside the machine reports. Initial wrong-profile probes and the intermediate notification-only pixel diff remain diagnostic artifacts, not accepted test results.

## Границы

Это адресная приёмка диагностики и ввода на одном CPU в QEMU. Она не является K8-регрессией, SMP-проверкой, физической аппаратной приёмкой или QA-06 длительной нагрузкой. Другой host UI acceptance для запуска доверенного демо-пакета всё ещё имеет отдельный alias mismatch `9200/19200`; Stage 624 его не закрывает. FAIL-05, QA-05 и QA-06 остаются открытыми.
