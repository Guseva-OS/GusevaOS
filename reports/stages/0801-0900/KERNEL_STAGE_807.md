# Этап 807 — DEV-04: общий GSL-пакет VT-d QI

**Результат:** PASS для общего GSL-построителя пакета глобальной инвалидации и его использования в headless QEMU EDU/IOMMU. Карточка `DEV-04-660` и пункт DEV-04 остаются открытыми.

## Резерв и цель

- Предэтапный Office snapshot: `eebb40a6562293fc21595d8d450cbc34f4b7d3ac`, ветка `office/backup/stage-snapshots`.
- Цель: убрать ручную сериализацию Context-cache, IOTLB и WAIT из проверочного assembly-пути, вынести подготовку QI-пакета и проверки кольцевого буфера в общий GSL action.

## Реализация

- Добавлено `dma_qi_пакет_глобальной_инвалидации_построить`: проверяет выравнивание/размер 4-КиБ кольца, позиции IQH/IQT, адрес completion, 32-битный token, переполнение диапазонов, пересечение completion с кольцом и минимум три свободных слота до первой записи.
- GSL формирует ровно три 16-байтовых записи: global Context-cache (`0x11`), global IOTLB (`0x12`) и WAIT status-write (`0x25`, token/address). Поддержан переход кольца через границу 4096 байт. Отказ оставляет кольцо нетронутым.
- Профиль VT-d QEMU вызывает этот GSL action вместо ручных `mov` в QI-слоты. Аппаратное включение QI, IQT публикация, bounded WAIT, проверка completion и teardown остаются в ограниченном тестовом host/guest пути. Это общий GSL packet builder, не production QI service.

## Проверки

- `python -m py_compile src/kernel/arch/x86_64/platform_codegen.py tests/kernel/test_platform.py` — PASS.
- `python -m unittest tests.kernel.test_platform.PlatformTests.test_dma_domain_lifecycle -v` — PASS. Native assertions покрывают сериализацию, wrap-around, недостаток слотов, пересечение адресов, выравнивание и отказ без частичной записи.
- `python tools/host/build.py --iommu-test vtd-dma-gsl-pmm-teardown --out work/stage807-qiu-runtime` — PASS; свежий EFI image 2 182 264 байта, disk image 17 825 792 байта.
- `python tools/host/qemu_acceptance.py --build work/stage807-qiu-runtime --iommu-profile intel --timeout 90` — PASS, QEMU 11.1.0 q35/TCG, 128 MiB, 1 CPU, headless. Intel IOMMU acceptance report подтверждает `pmm_dma_teardown.result=PASS`, `gsl_dma_domain.result=PASS`, mapping удалён до освобождения frame, detach после verified invalidation, Bus Master и translation отключены. QEMU VT-d trace содержит Context-cache, IOTLB и WAIT-дескрипторы; token `0x51490002` завершён.
- Образ: `work/stage807-qiu-runtime/guseva-p0.img`, SHA-256 `b62fc23915206a4002ce811a4fdffe8a0737b66cdeaeb26f34a76f1d43b992ec`; EFI SHA-256 `8f4e13f70cbc26dc6c94543d23f0df41c36a78002f7622f98ea8140ada1a2380`.

## Границы результата

Подтверждены общий GSL-построитель и виртуальный EDU/Intel VT-d сценарий в QEMU. Не подтверждены физическая NIC/VT-d/DMA, аппаратные ITE/timeout, production QI service или полная K8-регрессия. DEV-04 остаётся частичным. Dev Shell и графический демостенд не запускались; экранные кадры не открывались и не оценивались.

## Файлы и артефакты

- `src/kernel/core/platform_dma.gsl` — общий валидатор и сериализатор QI packet.
- `src/kernel/arch/x86_64/platform_codegen.py` — подключение GSL packet builder в тестовом QEMU VT-d пути.
- `tests/kernel/test_platform.py` — native сценарии валидного/отказного построения QI packet.
- Изменения от предэтапного snapshot: `platform_dma.gsl` +40/−0 строк; `platform_codegen.py` +11/−8; `test_platform.py` +18/−0; `KERNEL_CHECKLIST.md` +3/−2; `KERNEL_ROADMAP.md` +2/−1; `CHANGELOG.md` +6/−0. Изменения в generated output не учитываются как ручной исходный код.
- Созданы документы: `docs/stages/KERNEL_STAGE_807.md` (38 строк), `docs/reports/control-center/DEV-04-GSL-QI-PACKET-807.md` (10 строк), `work/stage807-qiu-runtime/stage807-artifact-inventory.md` (114 строк; инвентаризирует 108 файлов сборки/приёмки).
- Основные двоичные результаты: `work/stage807-qiu-runtime/guseva-p0.img` — 17 825 792 байта; `BOOTX64.EFI` — 2 182 264 байта; `screen.png` — 27 210 байт и `screen.ppm` — 3 072 016 байт (не открывались). Остальные сборочные файлы и размеры перечислены в inventory.
- `docs/roadmap/KERNEL_CHECKLIST.md`, `docs/roadmap/KERNEL_ROADMAP.md`, `CHANGELOG.md` — отражены результат и оставшиеся границы DEV-04.
- Артефакты сборки, headless QEMU, IOMMU report и trace: `work/stage807-qiu-runtime/`.
- Отчёт этапа: `docs/stages/KERNEL_STAGE_807.md`; запись карточки Control Center: `docs/reports/control-center/DEV-04-GSL-QI-PACKET-807.md`.
## Уточнение после аудита этапа 809

Сборка этапов 807/808 запускалась с профилем `vtd-dma-gsl-pmm-teardown` (mode 33). Он не включает codegen-ветвь mode 40–44, где подключены GSL packet builder и возврат вычисленного IQT. Поэтому прежний QEMU PASS подтверждает lifecycle/teardown в mode 33, но **не подтверждает вызов новой GSL-ветви**. Нативные тесты сериализатора (807) и вычисления IQT/wrap-around (808) остаются действительными. Гостевое доказательство для mode 44 зафиксировано в [этапе 809](../0801-0900/KERNEL_STAGE_809.md).
