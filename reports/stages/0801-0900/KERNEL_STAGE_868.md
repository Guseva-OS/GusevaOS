# Этап 868 — общая K8-регрессия после DMA/QI изменений

**Дата:** 30 ноября 2026 года  
**Результат:** PASS для согласованной однопроцессорной K8-регрессии и headless QEMU boot acceptance.  
**Родительский этап 864 / активная карточка DEV-04-660:** остаются в работе.

## Что проверено

После изменений DMA/QI и исправлений тестовой обвязки выполнены три полных набора:

- Compiler suite: 40 тестов — PASS.
- Kernel suite: 166 тестов — PASS.
- Integration suite: 26 тестов — PASS.
- Итого: 232 теста. Дополнительно свежая headless QEMU boot acceptance — PASS.

QEMU 11.1.0, q35/TCG, профиль рабочего стола, 128 MiB. Образ SHA-256: `e4a0c1e07dc91d2148a8cafef6af8e37ef2f036cd3423c1d391b99a98592e2c2`. UART transfer подтвердил запуск/валидацию/исполнение гостевого пакета (exit code 7301). Отчёт зафиксировал работающий supervisor 65544 и child 65546, активный route 62000 владельца 65546, `outstanding_ipc=0`, `observer_issues=[]`; мышь сообщила READY, событие доставлено. Первый кадр рабочего стола присутствовал.

## Исправления, необходимые для регрессии

- Обновлены prelude native harness-ов: добавлены `platform_dma.gsl` и `platform_network.gsl`, необходимые `platform_core.gsl`.
- Общая native test support теперь связывает тестовую заглушку `gsl_rt_panic_software_record` в harness-ах с panic path.
- Platform DLL profiles экспортируют `gsl_rt_test_pci_config`.
- Исправлен чрезмерно длинный linker command network parser через response file.
- Исправлен DMA/QI defect: неуспешный или просроченный Device-TLB WAIT больше не переводит уже requester-quiesced status-6 domain в quarantine; отказ возвращает код 3, сохраняя проверенный stop proof.
- Ledger acceptance сверён с фактическим production worker footprint: 24 страницы вместо устаревших 25; fixture теперь задаёт и allocated, и released counts.

## Точная граница результата

Это общая регрессия согласованного K8-набора и однопроцессорный QEMU boot, не SMP, не физический компьютер и не физическая NIC/IOMMU. Хотя QEMU подтвердил загрузку рабочего стола и доставку события мыши, этот boot-профиль не проверял клики с доказанной цепочкой до запуска приложения (`application_launch=null`, `desktop_clicks=null`). Он также не проверял восстановление QI после IQE. Поэтому этап 868 закрывает регрессионную контрольную точку, но **не закрывает этап 864, DEV-04 или физическую приёмку**.

## Команды и машинные результаты

```powershell
python -m unittest discover -s tests/compiler -p "test_*.py"
python -m unittest discover -s tests/kernel -p "test_*.py"
python -m unittest discover -s tests/integration -p "test_*.py"
python -X utf8 tools/host/build.py --out TEMP/stage868-k8-regression/qemu-build
python -X utf8 tools/host/test_boot.py --build TEMP/stage868-k8-regression/qemu-build
```

Логи: `TEMP/stage868-k8-regression/compiler-tests.log`, `kernel-tests-rerun.log`, `integration-tests.log`, `boot-test-ascii.log`; полный список — в `TEMP/stage868-k8-regression/artifact-inventory.md`. Предэтапный Office Git snapshot: `32f783daacc573f73d5b5a4b38e5fd9773e8d934` (ветка `office/backup/stage-snapshots`).

Следующая работа возвращается к незакрытой родительской цели DEV-04: восстановление QI после аппаратного/эмулируемого отказа и чёткое разделение recovery от fail-closed quarantine. Физическая NIC/IOMMU остаётся отдельной аппаратной приёмкой.
