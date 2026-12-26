# Этап 884 — DEV-04: K8-регрессия после QI owner-index проверок

**Дата:** 30 ноября 2026 года  
**Результат:** PASS для контрольного набора K8 и повторной QEMU загрузки. DEV-04 остаётся в работе.

## Предэтапный Office Git snapshot

До проверок отправлен snapshot `3e8585b6e1e8d635c74a53fe6a99f0ac4bfb18d0` в `office/backup/stage-snapshots`.

## Проверки

- Compiler: `python -X utf8 -m unittest discover -s tests/compiler -p "test_*.py"` — 40/40 PASS.
- Kernel: `python -X utf8 -m unittest discover -s tests/kernel -p "test_*.py"` — 166/166 PASS за 543.297 с.
- Integration: `python -X utf8 -m unittest discover -s tests/integration -p "test_*.py"` — 26/26 PASS. Всего 232 теста.
- Kernel output подтвердил SAFE-05 differential fuzz: GUP1/manifest 12 288 случаев каждый; user-buffer fuzz 4 096 сценариев, включая syscall 49, 63, 68, IPC и атомарные отказы.
- Свежая стандартная сборка профиля `рабочий-стол` — SUCCESS, 9 компонентов. EFI 2,330,112 байт, SHA-256 `928f3ac2fe6f335e8b8efc3afa014536672dea420eedd88338a7e5377e5a8197`.
- Один и тот же образ прошёл Intel q35/TCG QEMU 11.1.0 трижды: 3/3 PASS, 128 MiB, timeout 60 с. SHA-256 образа `70a86108d82c03b88ae0393eeaad5b1bd2867fa71d543b167f76244925e0e774`.
- В каждой приёмке подтверждены GUP1 upload/validation/execution, exit code 7301, supervisor 65544, child 65546, active route 62000, `outstanding_ipc=0`, `observer_issues=[]`, mouse READY и доставка события; первый кадр рабочего стола видим.
- Причинный click-to-app путь не подтверждён: `desktop_clicks=null`, `application_launch=null`. Физические VT-d/NIC и SMP не проверялись.

## Границы результата

Этап повторяет общую K8-регрессию уже после гостевых тестовых правок этапа 883, компиляции и интеграционной проверки. Он не принимает родительскую задачу DEV-04: реальные устройства, аппаратные VT-d/QI отказы и критерии click-to-app остаются неподтверждёнными. Новых изменений исходного кода в этапе 884 нет.

## Файлы и артефакты

| Путь | Назначение | Строки / размер |
|---|---|---:|
| `docs/stages/KERNEL_STAGE_884.md` | Этот отчёт | 42 строк; 4,456 байт |
| `docs/reports/control-center/DEV-04-K8-REGRESSION-884.md` | История этапа в карточке DEV-04-660 | 9 строк; 969 байт |
| `TEMP/stage884-k8/compiler-tests.log` | Compiler suite, 40/40 PASS | 166 строк; 12,957 байт |
| `TEMP/stage884-k8/kernel-tests.log` | Kernel suite, 166/166 PASS | 88 строк; 13,006 байт |
| `TEMP/stage884-k8/integration-tests.log` | Integration suite, 26/26 PASS | 5 строк; 130 байт |
| `TEMP/stage884-k8/build.log` | Свежая стандартная сборка | 243 строк; 30,004 байт |
| `TEMP/stage884-k8/qemu-boot-run1.log` | QEMU загрузка 1/3 | 588 строк; 69,795 байт |
| `TEMP/stage884-k8/qemu-boot-run2.log` | QEMU загрузка 2/3 | 585 строк; 69,333 байт |
| `TEMP/stage884-k8/qemu-boot-run3.log` | QEMU загрузка 3/3 | 583 строк; 69,025 байт |
| `TEMP/stage884-k8/build/BOOTX64.EFI` | EFI образ | 2,330,112 байт; SHA-256 `928f3ac2fe6f335e8b8efc3afa014536672dea420eedd88338a7e5377e5a8197` |
| `TEMP/stage884-k8/build/guseva-p0.img` | Одинаковый образ всех трёх запусков | 17,825,792 байт; SHA-256 `70a86108d82c03b88ae0393eeaad5b1bd2867fa71d543b167f76244925e0e774` |
| `TEMP/stage884-k8/build/build-report.json` | Fingerprint стандартной сборки | 243 строк; 29,761 байт |
| `TEMP/stage884-k8/build/interactive-report.json` | Итоговая QEMU приёмка | 583 строк; 69,025 байт |
| `TEMP/stage884-k8/build/screen.png` | Первый кадр QEMU | 27,210 байт |
