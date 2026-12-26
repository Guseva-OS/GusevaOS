# Этап 681 — DEV-04: IQE после частичного продвижения QI-очереди

**Статус: PASS в тестовом QEMU EDU-профиле. DEV-04 остаётся частичным.**

## Критерий

Если VT-d успешно обработал начало очереди invalidation, но получил IQE на следующем descriptor, ядро должно сверить фактический IQH/IQT, не считать последующий WAIT выполненным, не запускать DMA после IQE и изолировать тестовый requester.

## Реализация и результат

Добавлен профиль `vtd-dma-edu-qi-iqe-partial` (режим 24). Он публикует три QI-descriptor: допустимую global IOTLB invalidation, descriptor того же типа с ненулевым зарезервированным битом, затем WAIT с completion token. QEMU trace подтвердил порядок: первая инвалидация завершилась и IQH продвинулся к индексу 1; следующий descriptor вызвал IQE; WAIT не записал completion. Ядро приняло только ожидаемое состояние IQH=16 байт, IQT=48 байт и completion=0, отключило Bus Master EDU `00:04.0`, подтвердило TES/QIES и сохранённый IQE и не отправляло новые команды. В trace после IQE нет DMA-трансляций.

## Проверки

- Предэтапный Office Git snapshot: `c045a41a4951afc98295fe86dcf97b9eb2ce8cfd` (`681 — DEV-04 VT-d QI IQE после частичного продвижения очереди`).
- Свежая сборка режима 24 и QEMU acceptance: **PASS**, QEMU version not recorded (old qemu=16 was VT-d VER=0x10), q35/TCG/UEFI, 128 MiB, 1 CPU.
- Гостевой маркер: `IOMMU TEST PASS: partial QI progress accounted; requester quarantined after IQE`.
- QEMU trace: valid descriptor → `vtd_inv_desc_iotlb_global` → `vtd_inv_qi_head read head 1` → invalid `high 0x800 low 0x12`; последующих `vtd_dmar_translate` нет.
- QMP-снимок очереди подтверждает descriptors `(0x12,0)`, `(0x12,0x800)`, WAIT `(0x5149000100000025, completion GPA)`; completion остаётся `0`, хвост после 48 байт нулевой.
- Независимые QMP snapshots: input `GUSE`, target `0xdeadbeef`; DMA после IQE не изменил данные.
- Успешный профиль 21 `vtd-dma-edu-qi` пересобран после изменений и прошёл QEMU acceptance: **PASS**, image SHA-256 `96fd07e7e20afe1adbf57c42b75783bf29515343d90d8fbac60b5f9c9fb34ae1`.
- EFI режима 24: 1,344,512 байта, SHA-256 `6ce17704c0ef1e027b699350b11262b45a7ace665a13b5ccb51bd0845305e885`; образ: 17,825,792 байта, SHA-256 `1311c0b785a9d9c041da1e23a09359ba726119f8407705eecd221b38f0064714`.

## Границы

IQE создан намеренно неверным descriptor в QEMU; это не отказ физического VT-d. Проверен один EDU requester, а не несколько независимых DMA-доменов. Сценарий не реализует production DMA domains/allocator, общее восстановление IOMMU или управление очередью с несколькими клиентами. Hardware timeout/ITE, K8 и физическая проверка остаются открытыми; DEV-04 и KERNEL 1.0 не закрыты.

## Файлы этапа

| Файл | Назначение | Строки/изменение |
|---|---|---:|
| `src/kernel/arch/x86_64/platform_codegen.py` | test-only профиль частичного QI IQE | См. diff ниже |
| `tools/host/build_impl.py` | Профиль и номер режима 24 | См. diff ниже |
| `tools/host/qemu_acceptance.py` | Проверка порядка trace и снимка трёх descriptor | См. diff ниже |
| `docs/stages/KERNEL_STAGE_681.md` | Отчёт этапа | 40 строк |
| `docs/reports/control-center/DEV-04-VTD-QI-IQE-PARTIAL-681.md` | Сводка карточки | 14 строк |
| `TEMP/stage681-artifact-inventory.md` | Индекс сборок и доказательств | 28 строк |

Относительно предэтапного snapshot изменено в трёх файлах реализации: `platform_codegen.py` +76/−5, `build_impl.py` +4/−2, `qemu_acceptance.py` +36/−8. Документация: CHANGELOG +4 строки, roadmap +2, checklist +2/−2.

