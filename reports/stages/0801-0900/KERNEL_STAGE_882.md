# Этап 882 — DEV-04: контрольная K8-регрессия после DMA/QI recovery

**Дата:** 30 ноября 2026 года  
**Результат:** PASS для принятого однопроцессорного K8 набора и повторной headless QEMU загрузки. DEV-04 остаётся в работе.

## Предэтапный Office Git snapshot

Перед этапом создан и отправлен snapshot `c4814662914ea27c1a1c9228d4debaed6526ec7e` в ветку `office/backup/stage-snapshots`. Исходники этапа не менялись: это контрольная регрессия накопленных изменений после этапа 881.

## Проверки

- Compiler: `python -X utf8 -m unittest discover -s tests/compiler -p "test_*.py"` — 40/40 PASS.
- Kernel: `python -X utf8 -m unittest discover -s tests/kernel -p "test_*.py"` — 166/166 PASS за 518.180 с; в том числе SAFE-05 differential fuzz с 12 288 проверками буферов, syscall и отказов.
- Integration: `python -X utf8 -m unittest discover -s tests/integration -p "test_*.py"` — 26/26 PASS. Всего 232 теста.
- Свежая сборка стандартного профиля `рабочий-стол` — PASS, 9 компонентов. EFI: 2 327 552 байта, SHA-256 `0612ab4f56bd92f1af7fafef378922645c2b6168bd3cbe253a2315278e655772`.
- Один и тот же дисковый образ трижды прошёл `test_boot.py` с timeout 60 с: 3/3 PASS. Intel q35/TCG, 128 MiB, `--iommu-profile intel`. SHA-256 образа: `8c02f562fe567f9413ae736f4031ba2e24edcf2967c87aaacb8d9e9b27111892`.
- Во всех QEMU приёмках подтверждены UEFI/GUP1 upload, READY, исполнение гостевого пакета и exit code 7301; supervisor 65544, child 65546, активный route 62000, `outstanding_ipc=0`, `observer_issues=[]`, `MOUSE:DONE`, доставка события мыши и первый кадр 1280×800.
- ACPI MADT сообщает один enabled CPU и один IOAPIC; Intel DMAR discovery найден. Тест не запускал SMP.

## Границы результата

Этап подтверждает повторяемость согласованной K8 регрессии на текущем однопроцессорном исходном состоянии и загрузку одного и того же образа в QEMU. В QEMU отчёте `desktop_clicks` и `application_launch` равны `null`: причинная цепочка клика до запуска приложения не проверялась. Физическое VT-d/NIC и SMP не проверялись. Поэтому DEV-04 и пункты аппаратной приёмки остаются открытыми.

## Артефакты

| Файл | Назначение | Строки / размер |
|---|---|---:|
| `docs/stages/KERNEL_STAGE_882.md` | Этот отчёт | 46 строк; 5 333 байта |
| `docs/reports/control-center/DEV-04-K8-REGRESSION-882.md` | История этапа в Control Center | 11 строк; 1 123 байта |
| `TEMP/stage882-k8/compiler-tests.log` | Compiler suite, 40/40 PASS | 166 строк; 12 957 байт |
| `TEMP/stage882-k8/kernel-tests.log` | Kernel suite, 166/166 PASS | 88 строк; 13 006 байт |
| `TEMP/stage882-k8/integration-tests.log` | Integration suite, 26/26 PASS | 5 строк; 130 байт |
| `TEMP/stage882-k8/build.log` | Свежая сборка стандартного профиля | 243 строки; 30 004 байта |
| `TEMP/stage882-k8/qemu-boot.log` | QEMU run 1, PASS | 588 строк; 69 795 байт |
| `TEMP/stage882-k8/qemu-boot-run2.log` | QEMU run 2, PASS | 586 строк; 69 486 байт |
| `TEMP/stage882-k8/qemu-boot-run3.log` | QEMU run 3, PASS | 586 строк; 69 487 байт |
| `TEMP/stage882-k8/build/BOOTX64.EFI` | EFI образ | 2 327 552 байта; SHA-256 `0612ab4f56bd92f1af7fafef378922645c2b6168bd3cbe253a2315278e655772` |
| `TEMP/stage882-k8/build/guseva-p0.img` | QEMU диск | 17 825 792 байта; SHA-256 `8c02f562fe567f9413ae736f4031ba2e24edcf2967c87aaacb8d9e9b27111892` |
| `TEMP/stage882-k8/build/build-report.json` | Fingerprint сборки | 243 строки; 29 761 байт |
| `TEMP/stage882-k8/build/interactive-report.json` | Гостевая приёмка и наблюдаемые результаты | 588 строк; 69 795 байт |
| `TEMP/stage882-k8/build/iommu-discovery-intel-boot.log` | UART загрузки Intel IOMMU профиля | 462 строки; 28 495 байт |
| `TEMP/stage882-k8/build/screen.png` | Снимок первого кадра QEMU | 27 210 байт |
| `CHANGELOG.md` | Краткая история результата | +6 / −0 строк; 5 811 строк всего |
| `docs/roadmap/KERNEL_CHECKLIST.md` | Отметка этапа 882 и обновление текущих границ DEV-04 | +3 / −2 строки; 1 060 строк всего |
| `docs/roadmap/KERNEL_ROADMAP.md` | Текущая точка и следующий незакрытый критерий | +3 / −1 строка; 299 строк всего |

