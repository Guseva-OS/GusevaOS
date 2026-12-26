# Этап 853 — DEV-04: bounded-активация VT-d QI runtime

**Статус этапа:** завершён по целевым native, EFI build и headless Intel QEMU проверкам. **DEV-04 остаётся частичным.**

## Что сделано

- Добавлена GSL-активация kernel-owned QI runtime после подготовки ring и completion страниц на этапе 852.
- До MMIO-мутаций проверяются границы и выравнивание буферов, отсутствие alias, `ECAP.QI`, состояние TE/QIES, FSTS и пустая очередь IQH/IQT; неожиданные или внешне занятые состояния отклоняются.
- Неопределённое состояние публикуется как pinned до первого MMIO write. Включение QIES ограничено polling budget, затем проверяются GSTS, IQA, IQH/IQT и faults. Только полный readback переводит runtime в active status 4.
- Повторный вызов для status 4 проверяет состояние аппаратуры и не выполняет MMIO-записей. Для отсутствующего `ECAP.QI` сохраняется безопасный no-op; отказ preflight не меняет состояние регистров.
- Startup path вызывает активацию после подготовки QI страниц и сообщает результат в kernel log.

## Проверки и результаты

- `python -X utf8 -m unittest tests.kernel.test_platform.PlatformTests.test_common_objects_and_devices` — **PASS**, 1/1 за 19.135 с. Native harness проверил отсутствие QI capability, TE/QIES уже включённые извне, FSTS fault, непустой IQH, валидный запуск, сохранение pinned состояния при неподтверждённом GSTS переходе, отсутствие повторных записей при retry и идемпотентную проверку active состояния.
- EFI build `python -X utf8 tools/host/build.py --out work/stage853-qi-runtime` — **success**, загруженный образ 4 964 352 байта, disk image 17 825 792 байта; image SHA-256 `5513ea2e5741ab14d608360cd2df41b518486eee63308584360746fbd5031657`.
- Headless QEMU 11.1, q35/TCG, Intel IOMMU, 128 МиБ, 1 CPU, профиль `network-pci-lease` — **PASS**. Журнал подтверждает `kernel QI runtime is active and verified`, завершение boot path, проверки read-only BAR lease и CPL3 syscall 91, затем `KERNEL: halt`. Профиль проверяет загрузочный runtime и соседний PCI lease сценарий; он не выполняет DMA-транзакций.
- Отдельный общий интерактивный QEMU acceptance не дождался `MOUSE:DONE` и завершился по тайм-ауту. Он **не засчитывается** как успешная графическая приёмка. Это не основание запускать GUI для данного внутреннего этапа.

## Границы результата

Этап подтверждает запуск и bounded-активацию QI runtime в целевом headless QEMU профиле. Он не подтверждает реальную DMA-операцию, безопасное освобождение DMA-страниц после teardown, физический IOMMU/NIC, SMP или полную K8-регрессию. DEV-04 остаётся открытым; последующие этапы должны реализовать и проверить QI submission/receipt и только затем разрешать teardown.

Предэтапный Office snapshot: `979ef9e8eac72672af539710c297d27033187576`.

## Файлы и артефакты

| Файл | Назначение | Строк после этапа |
|---|---|---:|
| `src/kernel/core/platform_dma.gsl` | kernel-owned QI runtime activation, bounded verification и pinned uncertain state | 3044 |
| `src/kernel/core/platform_acceptance.gsl` | вызов активации при старте и kernel logging результата | 1966 |
| `tests/kernel/test_platform.py` | native fake-MMIO сценарии отказа, активации и retry | 2557 |
| `docs/stages/KERNEL_STAGE_853.md` | отчёт этого этапа | 46 |
| `docs/reports/control-center/DEV-04-QI-RUNTIME-ACTIVATION-853.md` | запись этапа для Control Center | 7 |
| `CHANGELOG.md` | история разработки | 5425 |
| `docs/roadmap/KERNEL_ROADMAP.md` | текущая точка DEV-04 | 252 |
| `docs/roadmap/KERNEL_CHECKLIST.md` | карточка этапа и ссылка на отчёт | 1024 |
| `work/stage853-native-test.log` | итоговый native test log | 19 |
| `work/stage853-qi-runtime/build-report.json` | manifest EFI build | 242 |
| `work/stage853-qemu-lease-intel.log` | headless QEMU acceptance log | 566 |
| `work/stage853-qemu-intel.log` | общий QEMU run с timeout, сохранён как ограничение | 1336 |
| `work/stage853-office-backup.log` | подтверждение предэтапного Office snapshot | 1342 |
| `work/stage853-progress.log` | карточка Control Center до записи результата | 17260 |
| `work/stage853-control-center-stage.log` | событие результата этапа в Control Center | 17269 |
| `work/stage853-control-center-offline.log` | результат обновления автономной панели | 1 |
| `work/control-center/offline-data.js` | сериализованное содержимое автономной панели | 1 |
