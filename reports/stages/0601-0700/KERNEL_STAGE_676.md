# Этап 676 — DEV-04: инвалидирование кэшированного IOTLB

**Статус:** PASS для register-based global invalidation в QEMU 11.1; DEV-04 остаётся частичным.

## Цель

Проверить полный порядок после получения кэшированного read-only перевода: сначала EDU читает RO IOVA, затем ядро глобально инвалидирует IOTLB и дожидается завершения команды, после чего повторная запись должна заново пройти page walk и завершиться fault.

## Результат

- Добавлен отдельный test-only профиль `vtd-dma-edu-invalidate` (режим 19); cold-write этапа 674 и cached-hit этапа 675 остаются независимыми профилями.
- Перед изменением регистра код проверяет версию VT-d и состояние QIES. Register-based invalidation отклоняется для версии 6+ и при включённом queued invalidation; также отказ происходит при уже установленном IVT или при таймауте.
- IOTLB_REG вычисляется динамически из ECAP.IRO. После записи global request код ждёт очистки IVT и принимает только IAIG=global.
- QEMU подтвердил порядок read → invalidate → write: запись в `0x07000000` после invalidation дала PPF, reason 5, source `0x0020`; IOVA и таблицы остались read-only, input сохранился как `GUSE`, output sentinel — `0xdeadbeef`.
- После сценария PCI Bus Master и translation выключены. W^X: 0 writable-executable pages; supervisor-only kernel, aliases=false. CPL3 acceptance вернул 14 страниц, `faults=0`, остаточных ресурсов нет.

## Проверка

```text
python tools/host/build.py --out TEMP/stage676-vtd-iotlb-invalidate --iommu-test vtd-dma-edu-invalidate --platform-case mouse-identify-transport
python tools/host/qemu_acceptance.py --build TEMP/stage676-vtd-iotlb-invalidate --iommu-profile intel --timeout 45
```

Сборка и QEMU acceptance завершились успешно. `boot-report.json` и `iommu-discovery-intel-report.json` содержат PASS; гостевой UART подтвердил invalidation marker, fault IOVA и очистку ресурсов. QEMU stderr содержит ожидаемую диагностику отказа записи по RO PTE.

## Архитектурная граница

Это доказательство одного сценария на QEMU 11.1/q35/TCG/UEFI, 128 МиБ, 1 CPU, legacy translation и тестовом EDU. Оно не реализует общий DMA mapping API, queued-invalidation очередь, контексты нескольких устройств или политику in-flight DMA для произвольного оборудования. Реальное VT-d и другая реализация IOMMU этим этапом не проверены. DEV-04 не закрыт.

Intel VT-d задаёт сериализованную очистку translation caches при изменении контекстных записей, а для second-level page-table entries — page-selective либо более широкую доменную invalidation. Register-based interface синхронный и недоступен при активной queued invalidation; версия 6+ должна использовать queued interface. См. [спецификацию Intel VT-d 4.1, разделы 6.2.2.1, 6.5.1 и 11.4.6.3](https://cdrdv2-public.intel.com/774206/vt-directed-io-spec%20.pdf).

## Изменения относительно snapshot

Office Git `backup/stage-snapshots`, commit `fb5723a2c8fc77d354e79fe896ad05936d7977d0`.

| Файл | Добавлено | Удалено | Назначение |
|---|---:|---:|---|
| `src/kernel/arch/x86_64/platform_codegen.py` | 48 | 4 | Профиль read → global IOTLB invalidate → RO write fault; fail-closed guards |
| `tools/host/build_impl.py` | 4 | 2 | Регистрация режима 19 |
| `tools/host/qemu_acceptance.py` | 7 | 2 | Проверка invalidation marker, fault и результата |

## Созданные файлы

| Файл | Строк | Назначение |
|---|---:|---|
| `docs/stages/KERNEL_STAGE_676.md` | 50 | Отчёт этапа |
| `docs/reports/control-center/DEV-04-VTD-IOTLB-INVALIDATION-676.md` | 23 | История и результат карточки Control Center |
| `TEMP/stage676-vtd-iotlb-invalidate-artifact-inventory.md` | 18 | Инвентарь файлов прогона |

Обновлены `CHANGELOG.md`, `docs/roadmap/KERNEL_ROADMAP.md` и `docs/roadmap/KERNEL_CHECKLIST.md`. DEV-04 остаётся незакрытым.
