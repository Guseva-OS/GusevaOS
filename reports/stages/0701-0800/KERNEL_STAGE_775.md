# Этап 775 — DEV-04: гостевая приёмка динамического IOVA map

**Дата:** 28 ноября 2026 года  
**Статус:** целевой критерий этапа подтверждён свежей Intel q35/TCG QEMU-сборкой; DEV-04 остаётся частичным.

## Цель и результат

Подключено действие Stage 774 `dma_смежный_iova_из_pt_пула_отобразить` к существующему гостевому профилю VT-d EDU/IQE. Гость выделил третью leaf PT из PMM-пула и отобразил одну read-only страницу по IOVA `0x07400000` в PDE 58. Проверены запись PDE/PTE и bitmap `7`; после остановки requester и quarantine отдельная PTE снята до QI/WAIT, а таблица осталась связанной с каталогом.

В завершающем IQE-профиле QMP подтвердил, что PDE 58 сохранилась, её leaf PTE очищена, bitmap остался `7`, все 6 кадров дерева таблиц и 3 data-кадра остались выделенными. Domain registry сохранил статус `quarantined`; IQE sticky, IQH=48, IQT=80, WAIT не завершён. Существующий cross-PDE mapping и его teardown также остались PASS.

## Проверки

- `python -m py_compile src/kernel/arch/x86_64/platform_codegen.py tools/host/qemu_acceptance.py` — PASS.
- `GUSEVA_PLATFORM_TEST_COUNTS=1 python tests/kernel/test_platform.py` — PASS, 10/10 тестов; включая динамическое выделение PT, cross-PDE map, отказ при нехватке пула, rollback и запрет мутации активного домена.
- `python tools/host/build.py --platform-case рабочий-стол --iommu-test vtd-dma-gsl-pmm-iqe-pool --out TEMP/stage775-dynamic-iova-qemu` — PASS (`build_status=success`).
- `python tools/host/qemu_acceptance.py --build TEMP/stage775-dynamic-iova-qemu --iommu-profile intel --timeout 120` — PASS; QEMU version not recorded (old qemu=16 was VT-d VER=0x10), q35/TCG, 128 МиБ. Итоговый машинный отчёт: `iommu-discovery-intel-report.json`.
- `dynamic_pmm_pt_pool_mapping`, `cross_table_dma_mapping`, `edu_dma_isolation`, `pmm_dma_iqe_quarantine` — PASS. IOVA `0x07400000`, physical `0x00116000`, PT3 `0x00113000`; после unmap PTE равна нулю. При IQE PMM-счётчики согласованы, все PT/data страницы retained, Bus Master и translation выключены после сценария.
- EFI: 2 172 928 байт, SHA-256 `5c406420ef4052f0e85bcacccb1a86b12344a1b5acdf29a1f6371ff5341f0891`. Образ: 17 825 792 байта, SHA-256 `9b4a21559a2122fea2aee4a6087a18cb877ac09508275072db992f71e9f909ad`.

## Границы

Проверен эмулируемый Intel VT-d EDU requester `00:04.0` в одном профиле; это не физическая NIC и не физическая DMA на сетевом устройстве. Не закрыты произвольные multi-requester recovery, ITE/timeout, физическая NIC, SMP и полная K8-регрессия. DEV-04 остаётся частичным. `TEMP/demo-active` не пересобирался и не заменялся: профиль этапа хранится отдельно в `TEMP/stage775-dynamic-iova-qemu`.

## Исходники и артефакты

| Файл | Назначение | Добавлено / удалено | Строк после этапа |
|---|---|---:|---:|
| `src/kernel/core/kernel.gsl` | Гостевой сценарий третьей PMM leaf PT, dynamic map и проверка PDE/PTE/bitmap | +25 / −10 | 2 441 |
| `src/kernel/arch/x86_64/platform_codegen.py` | QEMU-проверка PDE58/PT3 и unmap до QI/WAIT | +48 / −3 | 3 189 |
| `tools/host/qemu_acceptance.py` | QMP-снимок PT3, bitmap и retained кадров; проверка dynamic mapping | +56 / −10 | 5 615 |
| `docs/stages/KERNEL_STAGE_775.md` | Отчёт этапа | — | 36 |
| `docs/reports/control-center/DEV-04-PMM-DYNAMIC-IOVA-QEMU-775.md` | Доказательства для карточки Control Center | — | 22 |
| `TEMP/stage775-artifact-inventory.md` | Перечень файлов гостевого прогона, размеров и строк текстовых файлов | — | 124 |

Всего в каталоге профиля сборки и QEMU-приёмки **112 файлов**; полный перечень — в инвентаре артефактов (материал в рабочем архиве). Предэтапный Office Git snapshot: `ba19defda2909e45994e38abd21e41a1ad1749a2` (`backup/stage-snapshots`).
