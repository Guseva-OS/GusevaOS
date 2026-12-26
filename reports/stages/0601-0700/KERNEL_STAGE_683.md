# Этап 683 — DEV-04: построение VT-d контекста из DMA-домена

**Статус: PASS для программного построителя таблиц и обычной загрузочной регрессии. DEV-04 остаётся в работе.**

## Цель

Связать общий реестр DMA-доменов с Intel VT-d root/context tables: контекст должен строиться из зарегистрированного владельца PCI BDF, а неверная или несогласованная запись должна блокировать активацию. Не разрешать DMA только по программному флагу готовности.

## Реализация

- DMA-запись расширена до 64 байт и хранит адреса root table, context table и second-level page root вместе с DID и AW.
- Добавлено построение legacy root/context entries из зарегистрированного BDF и hardware domain ID. Для устройств одной PCI-шины используется одна bus context table.
- Проверяются выравнивание и границы адресов, ширина адреса, пустое/ожидаемое состояние записей и пересечения таблиц между собой и с реестром.
- Активация сверяет опубликованные значения записей чтением памяти; снятие контекста очищает requester entry только после подтверждения инвалидации; освобождение домена требует сначала снять контекст.
- Инициализация очищает только выровненные, допустимые и непересекающиеся таблицы.

## Проверки

- Предэтапный Office Git snapshot: `d3eb7653031ba128287739b35e38c448aafd0138` (`683 — связать DMA-домен с подтверждённым контекстом VT-d`).
- `python -m unittest tests.kernel.test_platform.PlatformTests.test_dma_domain_lifecycle` — PASS: два устройства на общей шине, проверка BDF/DID/AW, отказ при неверном readback, quarantine/detach/release и поколения дескрипторов.
- `python tools/host/build.py --out TEMP/stage683-vtd-context-builder` — PASS.
- `python tools/host/qemu_acceptance.py --build TEMP/stage683-vtd-context-builder --iommu-profile intel --timeout 50` — PASS, QEMU q35/TCG/UEFI, 128 МиБ, 1 CPU; ядро готово, 5 PCI-устройств оставлены с Bus Master disabled, ошибок приёмки нет.
- QEMU отчёт: обнаружен один VT-d unit; регистры не записывались; `discovery_only=true`, `iommu_enabled=false`, `dma_remapping_enabled=false`.
- EFI SHA-256: `d9ad5630165eb8bda3eb603d0e37ca95e339b8396d2fc91774b262747f96159a`; образ SHA-256: `32bd5145025c76b3f867b01641c7edce5862c452ebc2b68969607f5e25311bc0`.

## Ограничения и следующий шаг

Это программное построение и проверка таблиц, а не аппаратная DMA-изоляция. Таблицы пока не передаются VT-d через RTADDR/SRTP, Translation Enable не включается, завершение IOTLB invalidation не считывается с устройства, DMA-буферы/IOVA не выделяются. Параметр `invalidation_done` остаётся доверием к вызывающему ядровому коду. QEMU подтвердил загрузку без регрессии, но не исполнял новый GSL-построитель.

Следующий этап должен связать таблицы с VT-d MMIO транзакцией с readback и доказанным completion invalidation; Bus Master остаётся запрещённым при любом отказе. Затем нужны allocator/IOVA mappings, отзыв доменов для нескольких requester, timeout/ITE и общая K8-регрессия. Физическое оборудование этим этапом не проверялось.

## Файлы этапа

Относительно предэтапного snapshot изменены `src/kernel/core/platform_dma.gsl` (+161/−22 строки), `tests/kernel/test_platform.py` (+74/−30), `CHANGELOG.md` (+4/−0), `docs/roadmap/KERNEL_ROADMAP.md` (+2/−0) и `docs/roadmap/KERNEL_CHECKLIST.md` (+2/−2). Предыдущие посторонние изменения не включены. Созданы следующие документы:

| Файл | Назначение | Строк |
|---|---|---:|
| `docs/stages/KERNEL_STAGE_683.md` | Этот отчёт этапа | 45 |
| `docs/reports/control-center/DEV-04-VTD-CONTEXT-BUILDER-683.md` | Запись в истории карточки DEV-04 | 13 |
| `TEMP/stage683-artifact-inventory.md` | Инвентарь сборки и журналов | 107 |

Каталог сборки содержит 93 файла размером 46 290 990 байт; два внешних журнала этапа перечислены отдельно в инвентаре.

- Инвентарь сборки (материал в рабочем архиве)
- История карточки DEV-04 (материал в рабочем архиве)
