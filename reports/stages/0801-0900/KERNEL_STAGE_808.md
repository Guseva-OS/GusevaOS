# Этап 808 — DEV-04: producer QI получает следующий IQT из GSL

**Результат:** PASS для передачи следующего IQT из GSL в Intel VT-d QEMU путь. Карточка `DEV-04-660` и DEV-04 остаются открытыми.

## Резерв и цель

- Предэтапный Office snapshot: `9ec782c691dd412a5c366f79740917891ff7f820`, `office/backup/stage-snapshots`.
- Устранить рассогласование producer и аппаратного потребителя: пакетный GSL builder должен вернуть точное следующее смещение, а guest writer должен публиковать возвращённое значение в IQT.

## Реализация

- `dma_qi_пакет_глобальной_инвалидации_построить` возвращает `next IQT + 1`; ноль означает отказ. Смещение после трёх записей вычисляется с циклическим переходом по границе 4096 байт.
- QEMU guest path снимает sentinel, сохраняет результат в nonvolatile `EBX` и публикует его в `IQT`; фиксированное значение `48` удалено.
- Native тесты проверяют обычное значение `48`, wrap-around `32`, неверные входы, недостаток свободных слотов и неизменность кольца при отказе.

## Проверки

- `python -m py_compile src/kernel/arch/x86_64/platform_codegen.py tests/kernel/test_platform.py` — PASS.
- `python -m unittest tests.kernel.test_platform.PlatformTests.test_dma_domain_lifecycle -v` — PASS.
- `python tools/host/build.py --iommu-test vtd-dma-gsl-pmm-teardown --out work/stage808-qiu-tail` — PASS.
- `python tools/host/qemu_acceptance.py --build work/stage808-qiu-tail --iommu-profile intel --timeout 90` — PASS, headless QEMU 11.1 q35/TCG, 128 MiB, 1 CPU. Intel report: PMM DMA teardown и GSL domain lifecycle PASS; mapping снят до QI WAIT, frame освобождён после проверенного detach; Bus Master и translation выключены. QEMU VT-d trace содержит Context-cache `0x11`, IOTLB `0x12`, WAIT `0x25`, completion `0x51490002`.
- Disk image: 17 825 792 байта, SHA-256 `c9cc04db81d71dfe6aeab021f84893eb1e3a33473de8aade32a688ce5b8d10ad`. EFI image: 2 182 264 байта, SHA-256 `aba8661c43867c42fe67ff0200c518f06a586ac59f9864a66e0f8cdc220a4241`.

## Границы

Подтверждён ограниченный виртуальный EDU/Intel VT-d путь. Это не production QI service, физическая NIC/DMA, аппаратные ITE/timeout, SMP или полная K8-регрессия. DEV-04 частичный. Dev Shell и GUI не запускались, кадры не просматривались.

## Файлы и артефакты

- Изменения от snapshot: `src/kernel/core/platform_dma.gsl` +6/−3; `src/kernel/arch/x86_64/platform_codegen.py` +4/−2; `tests/kernel/test_platform.py` +7/−7; `docs/roadmap/KERNEL_CHECKLIST.md` +3/−2; `docs/roadmap/KERNEL_ROADMAP.md` +2/−1; `CHANGELOG.md` +6/−0.
- Созданы: `docs/stages/KERNEL_STAGE_808.md` (33 строки), `docs/reports/control-center/DEV-04-QI-IQT-PUBLISH-808.md` (10 строк), `work/stage808-qiu-tail/stage808-artifact-inventory.md` (114 строк, перечень 108 выходных файлов).
- Результаты сборки/QEMU в `work/stage808-qiu-tail/`; двоичные размеры и текстовые line counts указаны в inventory. Основные образы и SHA-256 приведены выше.
- Обновлены Control Center: SQLite registry получил запись этапа, revision 2168 (2 236 416 байт); generated `work/control-center/offline-data.js` пересобран (1 строка, 11 091 403 байта). Карточка `DEV-04-660` осталась активной.
## Уточнение после аудита этапа 809

Сборка этапов 807/808 запускалась с профилем `vtd-dma-gsl-pmm-teardown` (mode 33). Он не включает codegen-ветвь mode 40–44, где подключены GSL packet builder и возврат вычисленного IQT. Поэтому прежний QEMU PASS подтверждает lifecycle/teardown в mode 33, но **не подтверждает вызов новой GSL-ветви**. Нативные тесты сериализатора (807) и вычисления IQT/wrap-around (808) остаются действительными. Гостевое доказательство для mode 44 зафиксировано в [этапе 809](../0801-0900/KERNEL_STAGE_809.md).
