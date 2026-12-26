# Этап 886 — DEV-04: полный K8 после матрицы owner status

**Дата:** 30 ноября 2026 года  
**Результат:** PASS для согласованного K8 и трёх загрузок одного стандартного образа. DEV-04 остаётся в работе.

## Предэтапный Office Git snapshot

Перед проверкой отправлен snapshot `b4ac46569184b871d054c58c290e415784891b6c` в `office/backup/stage-snapshots`.

## Проверки

- Compiler: 40/40 PASS.
- Kernel: 166/166 PASS за 530.067 с; SAFE-05 differential fuzz прошёл, включая 12 288 проверок GUP1 и boot-manifest, 4 096 user-buffer сценариев и resolver/read/write/copy checks.
- Integration: 26/26 PASS. Всего 232 теста.
- Свежая сборка стандартного профиля `рабочий-стол` — SUCCESS, 9 компонентов. EFI 2,334,208 байт.
- Один и тот же образ Intel q35/TCG QEMU 11.1.0 прошёл 3/3 загрузки; 128 MiB, 1 CPU, timeout 60 с. SHA-256 образа `445e59b02ec1fded8c8febb07c253c4932e60e9daa9adfb86f07a52f48470068`.
- Все три запуска подтвердили GUP1 upload/validation/execution, exit code 7301, supervisor 65544, child 65546, active route 62000, `outstanding_ipc=0`, `observer_issues=[]`, mouse READY/event delivered и видимый первый кадр.
- Эти загрузки не проверяют причинную цепочку клика до приложения: `desktop_clicks=null`, `application_launch=null`. Физические VT-d/NIC и SMP не проверялись.

## Границы результата

Это полный однопроцессорный K8 regression после тестовой матрицы этапа 885 плюс повторяемая загрузка стандартного рабочего образа. Этап не закрывает родитель DEV-04: физическая NIC/IOMMU, аппаратные VT-d QI отказы и запуск приложений по клику остаются неподтверждёнными. Исходный код в этом этапе не менялся.

## Файлы и артефакты

| Путь | Назначение | Строки / размер |
|---|---|---:|
| `docs/stages/KERNEL_STAGE_886.md` | Этот отчёт | 42 строк; 4,249 байт |
| `docs/reports/control-center/DEV-04-K8-REGRESSION-886.md` | История этапа карточки DEV-04-660 | 11 строк; 1,035 байт |
| `TEMP/stage886-k8/compiler-tests.log` | Compiler suite, 40/40 PASS | 166 строк; 12,957 байт |
| `TEMP/stage886-k8/kernel-tests.log` | Kernel suite, 166/166 PASS | 88 строк; 13,006 байт |
| `TEMP/stage886-k8/integration-tests.log` | Integration suite, 26/26 PASS | 5 строк; 130 байт |
| `TEMP/stage886-k8/build.log` | Свежая стандартная сборка | 243 строк; 30,004 байт |
| `TEMP/stage886-k8/qemu-boot-run1.log` | QEMU загрузка 1/3 | 580 строк; 68,563 байт |
| `TEMP/stage886-k8/qemu-boot-run2.log` | QEMU загрузка 2/3 | 580 строк; 68,563 байт |
| `TEMP/stage886-k8/qemu-boot-run3.log` | QEMU загрузка 3/3 | 580 строк; 68,563 байт |
| `TEMP/stage886-k8/build/BOOTX64.EFI` | EFI образ | 2,334,208 байт; SHA-256 `e9d7b064a23aef956072ea13ffc2f5f28a885a751f4c3e3e27fac0c0d5a3ee19` |
| `TEMP/stage886-k8/build/guseva-p0.img` | Один образ всех трёх запусков | 17,825,792 байт; SHA-256 `445e59b02ec1fded8c8febb07c253c4932e60e9daa9adfb86f07a52f48470068` |
| `TEMP/stage886-k8/build/build-report.json` | Fingerprint сборки | 243 строк; 29,761 байт |
| `TEMP/stage886-k8/build/interactive-report.json` | Итоговая гостевая приёмка | 580 строк; 68,563 байт |
| `TEMP/stage886-k8/build/iommu-discovery-intel-boot.log` | UART загрузки | 454 строк; 27,959 байт |
| `TEMP/stage886-k8/build/screen.png` | Первый кадр рабочего стола | 27,210 байт |
