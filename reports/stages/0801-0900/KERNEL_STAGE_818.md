# Этап 818 — DEV-04: ограниченное ожидание VT-d QI через GSL

**Результат:** PASS для test-only Intel VT-d QEMU пути. DEV-04 и карточка `DEV-04-660` остаются в работе.

## Резерв и цель

- Предэтапный Office Git snapshot: `ac36985e776a08669cc996f3f2538258d2100714`, ветка `office/backup/stage-snapshots`.
- Перенести bounded polling завершения глобального QI WAIT из тестовой assembly-обвязки в machine-only GSL action; assembly должна использовать лишь код результата.
- Работа выполнена в канонической папке `<локальная папка>`. Dev Shell и экранные кадры не открывались.

## Реализация

- Добавлено действие `dma_qi_ожидать_ограниченно`. До MMIO оно проверяет базу регистров, бюджет, ожидаемые выровненные IQH/IQT, адрес completion token и сам токен.
- GSL ограниченно читает GSTS, FSTS, IQH, IQT и completion word. Успех требует совпадения обоих указателей и токена, установленного QIES и чистых VT-d fault/status bits. Результаты разделены: `1` — завершено, `2` — исчерпан бюджет, `3` — VT-d fault/status, `0` — неверные аргументы.
- Гостевая assembly вызывает GSL action вместо собственного polling loop. Completion storage расширен до 64 бит для безопасного чтения GSL; hardware token остаётся в младших 32 битах.
- QEMU acceptance требует новый UART-маркер успешного GSL WAIT; Native проверки проверяют пять отказных наборов аргументов до MMIO.

## Проверки

- `python -m unittest tests.compiler.test_ports -v` — **6/6 PASS**.
- `python -m py_compile src/kernel/arch/x86_64/platform_codegen.py tools/host/qemu_acceptance.py` — **PASS**.
- `python -m unittest tests.kernel.test_platform.PlatformTests.test_dma_domain_lifecycle -v` — **1/1 PASS**; lifecycle проверил классификацию QI pending/completion/timeout/IQE и quarantine.
- Свежая сборка `python tools/host/build.py --out work/stage818-gsl-qiwait --iommu-test vtd-context-gsl-device-tlb-active-map` — **PASS**. EFI: 2 187 776 байт, SHA-256 `2252ee8f15b9478e264d0f6414c03a4309f58b13934fe5b181609952b57af34d`; образ SHA-256 `630f221c4df660666f6694dfbcbeb45fbce77fd21b8345ab3feadc935dab3887`.
- Headless Intel VT-d QEMU acceptance — **PASS**, QEMU 11.1.0, q35/TCG, 128 MiB. GUP1 exit `7301`, outstanding IPC `0`, observer issues `0`. UART содержит маркер `IOMMU: GSL bounded QI WAIT completed with clean QIES/TE state`; VT-d trace подтверждает WAIT descriptor и последующее штатное отключение QI.
- Локальный inventory сборки, исходников и диагностик: инвентарь этапа (материал в рабочем архиве). Созданный автоматикой снимок экрана не просматривался.

## Ограничения

Проверен один test-only путь на UP QEMU. Timeout и hardware-fault ветки именно нового глобального WAIT action не были отдельно инъецированы. Этап не подтверждает production QI service, физическую DMA/NIC, SMP или полную K8-регрессию и не закрывает DEV-04.

## Файлы этапа

Изменения кода посчитаны относительно snapshot `ac36985e776a08669cc996f3f2538258d2100714`.

| Файл | Строк сейчас | Изменение | Назначение |
|---|---:|---:|---|
| `src/kernel/core/platform_dma.gsl` | 2124 | +36/−0 | Ограниченный GSL QI WAIT, проверка аргументов и состояний |
| `src/kernel/arch/x86_64/platform_codegen.py` | 4409 | +11/−13 | Вызов GSL action и 64-битное completion storage |
| `tools/host/qemu_acceptance.py` | 6166 | +3/−1 | Обязательный UART marker для QI WAIT |
| `tests/kernel/test_platform.py` | 2116 | +7/−0 | Native отказы некорректных аргументов |
| `docs/stages/KERNEL_STAGE_818.md` | 46 | новый | Отчёт этапа |
| `docs/reports/control-center/DEV-04-QI-WAIT-GSL-818.md` | 9 | новый | Сводка карточки Control Center |
| `docs/roadmap/KERNEL_CHECKLIST.md` | 989 | +3/−1 | Текущая точка и отметка подэтапа |
| `docs/roadmap/KERNEL_ROADMAP.md` | см. файл | +2/−1 | Результат и открытые границы |
| `CHANGELOG.md` | см. файл | +7/−0 | История этапа |
| `work/stage818-gsl-qiwait/stage818-artifact-inventory.md` | см. файл | новый | Размеры, строки и SHA-256 файлов этапа |
