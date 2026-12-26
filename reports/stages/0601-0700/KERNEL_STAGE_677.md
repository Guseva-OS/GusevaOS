# Этап 677 — DEV-04: отказ legacy VT-d invalidation при QIES

**Статус:** PASS для test-only guard-пути в QEMU. DEV-04 остаётся частичным.

## Цель

Проверить fail-closed ветвь register-based IOTLB invalidation, когда состояние указывает на активную queued invalidation. По VT-d register-based invalidation нельзя использовать одновременно с queued invalidation; этот этап проверяет отказ guard-кода, но не реализацию очереди.

## Изменение

- Добавлен отдельный режим `vtd-dma-edu-qie-guard` (внутренний режим 20).
- В тестовом коде QIES устанавливается только в локальной копии прочитанного status value перед проверкой guard. MMIO статусный регистр не изменяется; реальная queued-invalidation очередь не запускается.
- Ожидаемая ветвь отказывает до вычисления/записи команды IOTLB и не отправляет последующую запрещённую DMA-запись. Обычный режим этапа 676 не получает эту инъекцию.

## Результат и проверка

Сборка и QEMU acceptance прошли: q35/TCG/UEFI, 128 МиБ, один CPU. UART показал отказ legacy-пути и результат чтения FSTS.PPF=clear перед PASS-маркером. Маркер успешной invalidation отсутствует; acceptance не нашёл fault-IOVA record, значит запрещённая DMA-запись после guard-отказа не отправлялась. QMP подтвердил сохранность `GUSE` и sentinel `0xdeadbeef`; после отказа Bus Master и translation выключены. CPL3 acceptance: faults=0, возвращено 14 страниц, остаточных ресурсов нет. W^X verifier: 0 writable-executable pages, aliases=false.

```text
python tools/host/build.py --out TEMP/stage677-vtd-qies-guard --iommu-test vtd-dma-edu-qie-guard --platform-case mouse-identify-transport
python tools/host/qemu_acceptance.py --build TEMP/stage677-vtd-qies-guard --iommu-profile intel --timeout 45
```

`boot-report.json`: PASS. EFI: 1,341,952 байта, SHA-256 `048c079e894bbd90706aa96cc497ff2e33899b5acaa5eea5ed098a29bf77d2fd`. P0 image: 17,825,792 байта, SHA-256 `f5f07164fd7c509619156e1f86497187e3392c2d2155c6ac72d80f36b73df9e3`. Файлы и хеши перечислены в инвентаре (материал в рабочем архиве).

## Границы

QIES — синтетическая инъекция в локальное значение, а не подтверждение работы реального устройства при включённой queued invalidation. Этап не реализует queued-invalidation descriptors/ring, invalidation completion waiters, production DMA domains/allocator или физический VT-d. Отсутствие команды выведено из прохождения guard-ветви и проверено маркерами/отсутствием последующей DMA fault; отдельной аппаратной трассы MMIO-записей QEMU-приёмка не предоставляет. DEV-04, K8-регрессия и физическая проверка остаются открытыми.

## Snapshot и изменения

Предэтапный Office Git snapshot `backup/stage-snapshots`: `a276e20d8a7d309ed61bce40ed207148ac7ccccd`.

| Файл | Добавлено | Удалено | Назначение |
|---|---:|---:|---|
| `src/kernel/arch/x86_64/platform_codegen.py` | 23 | 7 | Test-only QIES guard injection и ожидаемый отказ до IOTLB command path |
| `tools/host/build_impl.py` | 4 | 2 | Режим сборки 20 |
| `tools/host/qemu_acceptance.py` | 21 | 11 | Проверка guard-маркера, отсутствия fault и результата cleanup |

## Созданные файлы

| Файл | Строк | Назначение |
|---|---:|---|
| `docs/stages/KERNEL_STAGE_677.md` | 48 | Технический отчёт |
| `docs/reports/control-center/DEV-04-VTD-QIES-GUARD-677.md` | 18 | Результат карточки Control Center |
| `TEMP/stage677-vtd-qies-guard-artifact-inventory.md` | 18 | Инвентарь сборки и QEMU-приёмки |

Этап записан в CHANGELOG, дорожную карту, чек-лист и историю карточки `DEV-04-664`. Карточка остаётся в работе; DEV-04 не закрыт.
