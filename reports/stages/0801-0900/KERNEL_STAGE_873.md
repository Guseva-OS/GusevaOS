# Этап 873 — DEV-04: K8-регрессия после QI recovery

**Дата:** 30 ноября 2026 года  
**Результат:** наборы compiler/kernel/integration PASS; свежий headless QEMU PASS при timeout 60 и 90 секунд (по 3 запуска). Один запуск с настройкой по умолчанию завершился timeout на HUP-03. DEV-04-660 остаётся в работе.

## Предэтапный Office snapshot

`91e9ef20a56371314fe3da99afba30dd08759aa7` (`office/backup/stage-snapshots`), перед началом этапа 873.

## Проверки

- Compiler: `python -m unittest discover -s tests/compiler -p "test_*.py"` — 40/40 PASS.
- Kernel: `python -m unittest discover -s tests/kernel -p "test_*.py"` — 166/166 PASS.
- Integration: `python -m unittest discover -s tests/integration -p "test_*.py"` — 26/26 PASS. Итого 232 теста.
- Свежая сборка обычного профиля рабочего стола успешна. EFI: 2 314 240 байт, SHA-256 `06a399f14ecaa15368b70aaf1f1705d406aebd8a0b302e7e3a2865201e87e4d4`. Образ: 17 825 792 байта, SHA-256 `5cbc094ec39ca3c293b24c0a5e1242344b75eaac32b15b16f6a41e8e3cb4fd94`.
- Headless QEMU 11.1.0, q35/TCG, 128 МиБ: те же самые байты образа дали 3/3 PASS с `--timeout 60` и 3/3 PASS с `--timeout 90`. Подтверждены гостевое исполнение (exit 7301), lifecycle пакета, `outstanding_ipc=0`, `MOUSE:READY`, доставка события мыши и первый кадр рабочего стола.

## Ограничение запуска по умолчанию

Первый запуск через `test_boot.py` с timeout по умолчанию 30 секунд завершился `GUP1 launch failed; kernel result=799980`: истёк ожидаемый ACK запуска HUP-03. Журнал сохранён как `TEMP/stage873-k8-regression/boot-test.log`, исходное JSON-состояние — `default-timeout30-failure.json`. После этого без изменения образа шесть запусков с timeout 60/90 секунд прошли. Причина задержки не установлена; дефолтный timeout нельзя считать надёжно прошедшим по одному успешному запуску.

## Что регрессия не доказывает

В acceptance `desktop_clicks` и `application_launch` отсутствуют (`null`). Поэтому тест не подтверждает причинную цепочку щелчок → IPC → запуск приложения → READY/окно. Не проверялись физические устройства, SMP или физический VT-d. Исходники ядра на этапе 873 не менялись; этап завершает контроль K8 после изменений этапа 872, но не закрывает DEV-04.

Приложенный сейчас UART-файл побайтно совпадает с уже сохранённым `TEMP/stage870-input-route/guest-uart.log`, SHA-256 `77dd9065638106916243230cd5c0c00c0f80360c2ed3fe6fcb5808546f9db3f5`. Нового запуска или дополнительных событий он не добавляет; его ограничения описаны в отчёте этапа 870.

## Артефакты и файлы этапа

| Файл | Назначение | Строки/размер |
|---|---|---:|
| `docs/stages/KERNEL_STAGE_873.md` | Этот отчёт | 35 строк |
| `docs/reports/control-center/DEV-04-K8-REGRESSION-873.md` | Краткий отчёт карточки | 9 строк |
| `TEMP/stage873-k8-regression/compiler-tests.log` | Compiler suite, PASS 40/40 | 165 строк |
| `TEMP/stage873-k8-regression/kernel-tests.log` | Kernel suite, PASS 166/166 | 87 строк |
| `TEMP/stage873-k8-regression/integration-tests.log` | Integration suite, PASS 26/26 | 4 строки |
| `TEMP/stage873-k8-regression/boot-test.log` | Неуспех исходного 30-секундного ожидания | 10 строк |
| `TEMP/stage873-k8-regression/boot-test-timeout60-run{1,2,3}.log` | Три повторных acceptance PASS | 577–578 строк каждый |
| `TEMP/stage873-k8-regression/boot-test-timeout90{,-run2,-run3}.log` | Три повторных acceptance PASS | 581–584 строки каждый |
| `TEMP/stage873-k8-regression/qemu-build/build-report.json` | Fingerprint сборки и SHA образов | 243 строки |
| `TEMP/stage873-k8-regression/qemu-build/interactive-report.json` | QEMU acceptance и гостевые маркеры | 578 строк |
| `work/control-center/offline-data.js` | Обновлённая автономная копия реестра и этапов | 1 строка |
| `work/control-center/offline-state.js` | Состояние автономной панели | 1 строка |
| `CHANGELOG.md` | Запись результата K8 | +5 / −0 строк |
| `docs/roadmap/KERNEL_CHECKLIST.md` | Этап 873; DEV-04 остаётся открытым | +1 строка |
| `docs/roadmap/KERNEL_ROADMAP.md` | Текущая точка этап 873 | +2 / −1 строки |

Исходники и тестовый код не изменялись.
