# Этап 675 — DEV-04: повторный доступ к read-only IOVA через IOTLB

**Статус:** PASS для отдельного профиля QEMU 11.1; DEV-04 остаётся частичным.

## Цель

Воспроизвести последовательность «EDU читает read-only IOVA, затем пытается записать в ту же IOVA» и отделить запрет по кэшированному IOTLB разрешению от cold-write fault, принятого на этапе 674.

## Результат

- Добавлен отдельный build-профиль `vtd-dma-edu-read-cache` (внутренний режим 18). Он не меняет штатную сборку или профиль холодной записи.
- QEMU EDU сначала прочитал read-only IOVA `0x07000000`, затем выполнил запрещённую запись туда же. Буфер остался `GUSE`; QEMU 11.1 не выставил FSTS.PPF и не создал fault record на этом IOTLB-hit пути.
- RW output IOVA `0x07001000` сохранила sentinel `0xdeadbeef`. После проверки отключены PCI Bus Master и VT-d translation.
- QMP acceptance проверил таблицы и права RO/RW; W^X verifier подтвердил 0 writable-executable pages, supervisor-only kernel mappings, aliases=false. CPL3 acceptance вернул 14 страниц, `faults=0`, затем ядро остановилось штатно.
- Профиль cold-write этапа 674 сохранён отдельно и по-прежнему проверяет PPF/reason 5/source `0x0020`. Отсутствие PPF в read-cache профиле не трактуется как разрешение записи: содержимое не изменилось.

## Запуск и артефакты

```text
python tools/host/build.py --out TEMP/stage675-vtd-dma-read-cache --iommu-test vtd-dma-edu-read-cache --platform-case mouse-identify-transport
python tools/host/qemu_acceptance.py --build TEMP/stage675-vtd-dma-read-cache --iommu-profile intel --timeout 45
```

Оба завершились успешно; `boot-report.json` содержит `result=PASS`. EFI SHA-256: `08963337ee058c048afbe2fe5b8acc1786f14d5225a10c429d149789cb22a986`. P0 image SHA-256: `d8e471cde906df593ede945bc22c38707afbb06f3a3bd63b05de37acec50aef5`. Подробные пути и размеры — в инвентаре (материал в рабочем архиве).

## Границы результата

Это проверка конкретной модели QEMU 11.1/q35/TCG/UEFI, 128 МиБ, 1 CPU и тестового устройства EDU. Она не доказывает то же поведение на физическом VT-d и других IOMMU. Не закрыты production DMA allocator/domains, полный набор отказов, общая K8-регрессия и физическая приёмка; DEV-04 остаётся частичным.

## Изменения относительно предэтапного snapshot

Office Git `backup/stage-snapshots`, commit `698d99f608127a04c901efb3c81164898623a510`.

| Файл | Добавлено | Удалено | Назначение |
|---|---:|---:|---|
| `src/kernel/arch/x86_64/platform_codegen.py` | 18 | 2 | Отдельный read-cache сценарий и общий cleanup |
| `tools/host/build_impl.py` | 3 | 2 | Регистрация профиля теста |
| `tools/host/qemu_acceptance.py` | 14 | 5 | Раздельная проверка cold-write fault и cached denial |

## Созданные файлы

| Файл | Строк | Назначение |
|---|---:|---|
| `docs/stages/KERNEL_STAGE_675.md` | 48 | Отчёт этапа |
| `docs/reports/control-center/DEV-04-VTD-READ-CACHE-675.md` | 23 | Запись результата в карточку Control Center |
| `TEMP/stage675-vtd-dma-read-cache-artifact-inventory.md` | 20 | Инвентарь артефактов |

Обновлены `CHANGELOG.md`, `docs/roadmap/KERNEL_ROADMAP.md` и `docs/roadmap/KERNEL_CHECKLIST.md`; DEV-04 не закрыт.
