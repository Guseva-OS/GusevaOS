# Этап 820 — DEV-04: гостевая проверка fault/status ветки GSL QI WAIT

**Результат:** PASS для QEMU Intel VT-d test-профиля. DEV-04 и карточка `DEV-04-660` остаются в работе.

## Резерв и цель

- Предэтапный Office Git snapshot: `f932a17972d2987e11773d9df8a2c882ab5878a5`, ветка `office/backup/stage-snapshots`.
- Проверить, что новый GSL bounded QI WAIT читает реальный VT-d fault status и возвращает код `3` при аппаратно наблюдаемом IQE.
- Работа выполнена в канонической папке `<локальная папка>`; Dev Shell и экранные кадры не запускались и не открывались.

## Реализация

- В существующем профиле `vtd-context-gsl-device-tlb-active-iqe-postpub` после публикации намеренно неверного Device-TLB descriptor гостевой сценарий подтверждает фактический QEMU FSTS.IQE, ожидаемые IQH/IQT и незаполненный WAIT token.
- Затем гостевой код вызывает `dma_qi_ожидать_ограниченно` с выровненными аргументами и бюджетом в один опрос и требует результат `3` (VT-d fault/status). Новый UART marker обязателен для host acceptance.
- Сценарий также сохраняет прежние проверки fail-closed поведения: активный GSL-домен помещён в quarantine, повторная активация и сериализация отклонены, context/mapping сохранены, teardown не выполнялся, Bus Master выключен.

## Проверки

- `python -m py_compile src/kernel/arch/x86_64/platform_codegen.py tools/host/qemu_acceptance.py` — **PASS**.
- `python -m unittest tests.compiler.test_ports -v` — **6/6 PASS**.
- Свежая сборка `python tools/host/build.py --out work/stage820-gsl-qiwait-fault --iommu-test vtd-context-gsl-device-tlb-active-iqe-postpub` — **PASS**. EFI: 2 188 800 байт, SHA-256 `97ffb494daa3be3c0d0564d3fe949e23cfd7d3d7bf2bdb26998f75fd67a707ff`; образ SHA-256 `9a2b07b9e0b8cf3767bf6db9a43ccc1729bbb954fd4a7c9650e98bc26f9b2812`.
- Headless Intel VT-d QEMU acceptance — **PASS**, QEMU 11.1.0, q35/TCG, 128 MiB. GUP1 exit `7301`, outstanding IPC `0`, observer issues `0`. UART подтвердил `IOMMU: GSL bounded QI WAIT stopped on VT-d fault/status`. Acceptance report зафиксировал `PASS_QEMU_IQE_FAIL_CLOSED`, IQE=1/ITE=0, quarantine, сохранение context/mapping и отсутствие teardown.
- Артефакты сборки и диагностики (материал в рабочем архиве). Созданный автоматикой экранный кадр не просматривался.

## Ограничения

Это реальный IQE VT-d в QEMU, вызванный намеренно неверным Device-TLB descriptor. Новый WAIT action проверил status-ветку уже установленного FSTS.IQE; это не доказывает production QI service, физический IOMMU/NIC, DMA-транзакцию, аппаратный ITE/timeout, SMP или полную K8-регрессию. DEV-04 остаётся открытым.

## Файлы этапа

Изменения кода посчитаны относительно snapshot `f932a17972d2987e11773d9df8a2c882ab5878a5`.

| Файл | Строк сейчас | Изменение | Назначение |
|---|---:|---:|---|
| `src/kernel/arch/x86_64/platform_codegen.py` | 4428 | +10/−0 | Вызов GSL WAIT на фактическом IQE и требование результата 3 |
| `tools/host/qemu_acceptance.py` | 6170 | +2/−0 | Acceptance требует UART marker fault/status |
| `docs/stages/KERNEL_STAGE_820.md` | 42 | новый | Отчёт этапа |
| `docs/reports/control-center/DEV-04-QI-WAIT-FAULT-820.md` | 9 | новый | Сводка карточки Control Center |
| `docs/roadmap/KERNEL_CHECKLIST.md` | 993 | +3/−1 | Текущая точка и отметка подэтапа |
| `docs/roadmap/KERNEL_ROADMAP.md` | 237 | +2/−1 | Результат и открытые границы |
| `CHANGELOG.md` | 5219 | +7/−0 | История этапа |
| `work/stage820-gsl-qiwait-fault/stage820-artifact-inventory.md` | 108 | новый | 100 файлов: размеры, строки и SHA-256 |
