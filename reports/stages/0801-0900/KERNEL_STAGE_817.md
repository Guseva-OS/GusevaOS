# Этап 817 — DEV-04: ограниченное отключение VT-d QI через GSL

**Результат:** PASS для test-only Intel VT-d QEMU пути. Карточка `DEV-04-660` и пункт DEV-04 остаются в работе.

## Резерв и цель

- Предэтапный Office Git snapshot: `b941dce810e65114f29f02853fc211ffe8f9d988`, ветка `office/backup/stage-snapshots`.
- Убрать последний прямой assembly путь отключения QI после подтверждённого WAIT: проверять TE/error status, ограниченно дожидаться GSTS.QIES=0 и не продолжать при отказе.
- Работа выполнена в канонической папке `<локальная папка>`; Dev Shell не запускался, экранные кадры не открывались.

## Реализация

- Добавлено GSL-действие `dma_qi_выключить_ограниченно`. Оно требует выровненную VT-d register base ниже 4 GiB, бюджет `1..1,000,000`, выключенный TE и отсутствие PPF/ITE/IQE.
- Если QIES ещё установлен, действие требует GCMD.QIE, снимает только QIE, сохраняя остальные прочитанные command bits, и ограниченно опрашивает GSTS до подтверждённого QIES=0. При уже снятом QIES допускается только чистое состояние с TE=0. Ошибка или исчерпание бюджета возвращают отказ.
- Тестовый guest path вызывает GSL вместо собственной assembly записи GCMD и poll loop. До штатного вызова проверяются invalid base и нулевой бюджет; снимок GSTS.QIES до/после подтверждает отсутствие мутации от отказных вызовов.
- Host QEMU acceptance требует UART-маркеры отказов до MMIO и успешного завершения GSL-отключения.

## Проверки

- `python -m unittest tests.compiler.test_ports -v` — **6/6 PASS**.
- `python -m py_compile src/kernel/arch/x86_64/platform_codegen.py tools/host/qemu_acceptance.py` — **PASS**.
- `python -m unittest tests.kernel.test_platform.PlatformTests.test_dma_domain_lifecycle -v` — **1/1 PASS**; GSL invalid-base/zero-budget отказы проверены до MMIO.
- Сборка `python tools/host/build.py --out work/stage817-gsl-qies-disable --iommu-test vtd-context-gsl-device-tlb-active-map` — **PASS**; EFI 2 186 752 байта, SHA-256 `0b7c80f0ac33a8743ae3461703ab1434059cec22f5fc27f1e6c3fbf1760b2502`; образ SHA-256 `adc6f886b69e6ba91988c6b68dc6817285c80b87f3da10323b77e90dd6b649de`.
- Headless QEMU acceptance — **PASS**, QEMU 11.1.0 q35/TCG, 128 MiB, один CPU; гостевой GUP1 exit `7301`, IPC pending `0`, observer issues `0`. UART подтвердил безопасные отказы, завершённый QI WAIT и GSL-отключение с TE=0; VT-d trace содержит переход QI enabled `1` → `0`.
- Локальные артефакты (материал в рабочем архиве): 101 файл, включая отчёт QEMU, UART, QI trace, образ и сборочные файлы. Автоматически созданный графический кадр не просматривался.

## Ограничения

Проверен один test-only однопроцессорный путь в QEMU; отдельная инъекция тайм-аута именно при снятии QIES не выполнялась. Не подтверждены production QI service, физическое VT-d/DMA/NIC, SMP и полная K8-регрессия. Это не закрывает DEV-04.

## Файлы этапа

Изменения исходников подсчитаны относительно предэтапного snapshot `b941dce810e65114f29f02853fc211ffe8f9d988`.

| Файл | Строк сейчас | Изменение | Назначение |
|---|---:|---:|---|
| `src/kernel/core/platform_dma.gsl` | 2088 | +36/−0 | GSL bounded QI disable и fail-closed проверка |
| `src/kernel/arch/x86_64/platform_codegen.py` | 4411 | +27/−11 | Гостевой путь вызывает GSL action |
| `tools/host/qemu_acceptance.py` | 6164 | +2/−1 | Приёмка требует маркеры GSL disable/refusal |
| `tests/kernel/test_platform.py` | 2109 | +4/−0 | Native проверка отказов аргументов до MMIO |
| `docs/stages/KERNEL_STAGE_817.md` | 46 | новый | Отчёт этапа |
| `docs/reports/control-center/DEV-04-QI-DISABLE-GSL-817.md` | 9 | новый | Сводка карточки Control Center |
| `docs/roadmap/KERNEL_CHECKLIST.md` | 987 | +3/−1 | Текущая точка и запись этапа |
| `docs/roadmap/KERNEL_ROADMAP.md` | 234 | +2/−1 | Текущий результат и открытые границы |
| `CHANGELOG.md` | 5198 | +7/−0 | История этапа 817 |
| `work/stage817-gsl-qies-disable/stage817-artifact-inventory.md` | 107 | новый | 101 локальный артефакт: размер, строки, SHA-256 |
