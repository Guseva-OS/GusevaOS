# Этап 673 — DEV-04: ограниченный VT-d DMA-тест на QEMU EDU

**Статус:** PASS для узкого Intel VT-d/QEMU EDU сценария. DEV-04 остаётся частичным; это не подтверждение готового общего DMA-драйвера.

## Результат

В test-only профиле `vtd-dma-edu` ядро проверило QEMU EDU (`1234:11e8`, PCI `00:04.0`, BAR0 `0x81000000`), создало отдельную UC-разбивку 2 МиБ BAR-области на 4-КиБ PTE, опубликовало legacy VT-d root/context и 39-битный второй уровень, затем включило перевод адресов и Bus Master только на время проверки.

- Разрешённые RAM → EDU и EDU → разрешённая RAM передачи завершились; данные `GUSE` совпали.
- Запись EDU в непредоставленный IOVA вызвала VT-d write fault reason 5 для source ID `0x0020`; защищённый целевой `0xdeadbeef` не изменился.
- QEMU acceptance снял root/context/second-level таблицы, BAR PTE, буферы и независимо проверил адреса, reserved bits, ровно два DMA leaf mapping, UC-диапазон BAR и защитные отображения ядра.
- После сценария Bus Master и translation выключены. Ядро продолжило CPL3/QEMU-проверку и завершилось штатно; `faults=0`, утечек ресурсов нет.

**Приёмка:** QEMU 11.1.0, q35, TCG, UEFI, 128 МиБ, один CPU; сборка `mouse-identify-transport` с test-only `vtd-dma-edu`. Полная K8-регрессия и физическое оборудование не проверялись.

## Артефакты

- Каталог: `TEMP/stage673-vtd-dma-edu/`
- `BOOTX64.EFI`: 1,340,928 байт; SHA-256 `57d977715d1eda5b7ceffd26c3bd92686c255860b4ed4843f6fa7da1a90cf62e`.
- `guseva-p0.img`: 17,825,792 байт; SHA-256 `60a728befedacc2181245dfd43b3133294579112f90e0fd02e838065f4c72952`.
- `iommu-discovery-intel-report.json`: DMA isolation PASS, fault reason 5, target unchanged, Bus Master/translation off after test.
- `protection-report.json`: W^X включён, пользовательских отображений ядра нет, 13 table pages, writable-executable pages 0, aliases false.
- `boot.log`, `qemu.stderr.log`, `page-tables.bin`, `vtd-edu-*.bin`, `memory-report.json`, `scheduler-report.json` и `boot-report.json` сохранены в каталоге.

## Изменённые файлы

Сравнение с предэтапным Office snapshot `5d55019dd274b5c0c890979e48c824b65463009b`:

| Файл | Добавлено | Удалено | Назначение |
|---|---:|---:|---|
| `src/kernel/arch/x86_64/platform_codegen.py` | 456 | 0 | Test-only EDU BAR mapping и сценарий разрешённого/запрещённого DMA |
| `tools/host/build_impl.py` | 3 | 2 | Выбор профиля `vtd-dma-edu` |
| `tools/host/qemu_acceptance.py` | 116 | 4 | EDU в QEMU, QMP capture, проверка IOMMU и отчёт |
| `tools/host/protection_check.py` | 16 | 5 | Поддержка отдельно снятой тестовой PT и UC-MMIO страниц |

Этот этап **не** реализует production DMA allocator, общие домены для устройств, выдачу DMA buffers приложениям, полноценные отказные сценарии, сброс/восстановление IOMMU после произвольного сбоя, общую регрессию K8 или физическую приёмку. DMA remapping отключён сразу после теста и не включается в штатном профиле.

**Предэтапная резервная точка:** Office Git `backup/stage-snapshots`, commit `5d55019dd274b5c0c890979e48c824b65463009b`.
