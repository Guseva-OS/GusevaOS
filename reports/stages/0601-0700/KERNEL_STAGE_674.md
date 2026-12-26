# Этап 674 — DEV-04: права read-only для DMA-страницы

**Статус:** PASS для проверенного QEMU EDU сценария; DEV-04 остаётся частичным.

## Цель

Подтвердить, что VT-d различает второуровневые права DMA: устройство может читать и записывать предоставленную RW-страницу, но не может записать страницу, отображённую только для чтения.

## Результат

- QEMU EDU (`1234:11e8`, `00:04.0`) выполнил разрешённые передачи через `0x07001000` с правами RW.
- Перед отказной проверкой внутренний DMA-буфер EDU был загружен маркером `0x41414141`; обратная передача подтвердила маркер в разрешённой цели.
- Первой DMA-операцией к input IOVA `0x07000000` стала запись. При leaf PTE `0x05cea001` (R=1, W=0) VT-d выставил PPF; QEMU stderr зафиксировал `sspte permission error`, reason 5, IOVA `0x07000000`, write=1. Fault record сообщил source ID `0x0020`.
- Input после отказа остался `GUSE`; output sentinel остался `0xdeadbeef`. После проверки ядро отключило PCI Bus Master и VT-d translation.
- QMP acceptance независимо проверил root/context/second-level таблицы, ровно два leaf mapping и права input/output. W^X проверка: 13 таблиц страниц, 0 writable-executable pages, нет user mappings и aliases. Соседний CPL3 mouse-identify сценарий завершился с 14 возвращёнными страницами, `faults=0`, без остаточных ресурсов.

## Исследованное поведение QEMU при повторном доступе

Дополнительная диагностическая сборка прочитала read-only IOVA до попытки записи. Запись не изменила `GUSE`, однако FSTS.PPF остался нулевым и не появился fault record. Это отличается от проверенного cold-write сценария. В исходнике QEMU 11.1 IOTLB-hit путь берёт cached PTE и access flags и возвращает отображение с сохранёнными правами без повторного page-walk; это согласуется с наблюдением, что запись блокируется, но fault не записывается. Это ограничение fault-reporting пути QEMU, а не доказательство обхода защиты; сохранность input проверена. Для иных IOMMU, реального оборудования и ядра после последующего обновления таблиц эта последовательность отдельно не подтверждена.

Ссылки на исходный код QEMU 11.1: [`intel_iommu.c`, IOTLB hit и перевод прав](https://raw.githubusercontent.com/qemu/qemu/v11.1.0/hw/i386/intel_iommu.c#L1973-L1983), [`intel_iommu.c`, формирование perm из cached access flags](https://raw.githubusercontent.com/qemu/qemu/v11.1.0/hw/i386/intel_iommu.c#L2082-L2092), [`edu.c`, направление EDU DMA](https://raw.githubusercontent.com/qemu/qemu/v11.1.0/hw/misc/edu.c#L134-L164).

## Приёмка и границы

Сборка и QEMU 11.1 q35/TCG/UEFI, 128 МиБ, один CPU. Прошли build, Intel VT-d EDU acceptance, QMP снимки таблиц, защита W^X и CPL3 acceptance. Чек-лист подтверждает только этот test-only профиль. Не подтверждены production DMA allocator, домены произвольных устройств, полный отказный набор, K8-регрессия, SMP или физическое оборудование. DEV-04 не закрыт.

## Артефакты

- Основной прогон: `TEMP/stage674-vtd-dma-readonly/`.
- Диагностический read-then-write прогон: `TEMP/stage674-read-cache-observation/`; ожидаемый для этого probe гостевой `FAIL` сохранён как наблюдение, а не принят как положительная проверка fault reporting.
- EFI: 1,341,440 байт, SHA-256 `999273174e865f592b5053d7e8944adc190d4c58195fca14fa14d7307e0f095c`.
- P0 image: 17,825,792 байт, SHA-256 `c95cb55607ad90223d704dc282fd2daa3b9d69b29b924bbf54491daccbb903f6`.
- Точные пути журналов, отчётов QMP и размер ключевых файлов перечислены в инвентаре (материал в рабочем архиве).

## Изменения относительно предэтапного snapshot

Office Git `backup/stage-snapshots`, commit `75c8112a4d25757dc26ebb0bb11e58d1189be895`.

| Файл | Добавлено строк | Удалено строк | Роль |
|---|---:|---:|---|
| `src/kernel/arch/x86_64/platform_codegen.py` | 75 | 14 | Read-only PTE, проверенная DMA-последовательность, fault address и диагностические значения |
| `tools/host/qemu_acceptance.py` | 12 | 7 | Проверка RO/RW PTE, fault IOVA/source/reason и неизменности данных |

Документы этапа созданы в канонической папке:

| Файл | Строк | Назначение |
|---|---:|---|
| `docs/stages/KERNEL_STAGE_674.md` | 52 | Полный отчёт этапа |
| `docs/reports/control-center/DEV-04-VTD-READONLY-DMA-674.md` | 42 | Результат для карточки Control Center |
| `TEMP/stage674-vtd-dma-edu-artifact-inventory.md` | 32 | Пути и размеры артефактов |

Изменения документации относительно snapshot: `CHANGELOG.md` +8/−1; `docs/roadmap/KERNEL_ROADMAP.md` +1/−1; `docs/roadmap/KERNEL_CHECKLIST.md` +1/−1. Отчёт карточки: `DEV-04-VTD-READONLY-DMA-674.md` (материал в рабочем архиве).
