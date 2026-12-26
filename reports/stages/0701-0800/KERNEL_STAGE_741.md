# Этап 741 — UI-09: проверка дескриптора ресурсов UEFI PCI BAR

**Предэтапный Office Git snapshot:** `3ce32ebf79ebb96f43d8986fbb59374616b5f6ac` (`741 — UEFI read-only PCI BAR resource handoff`).

## Результат

Добавлен чистый GSL-валидатор одиночного QWORD Address Space Descriptor формата, возвращаемого `EFI_PCI_IO_PROTOCOL.GetBarAttributes()`. Он проверяет заголовок и длину descriptor, End Tag, нулевой checksum, допустимые общие флаги, отсутствие address translation, корректную арифметику диапазона, соответствие ресурса типу BAR и точное совпадение базового адреса и размера с BAR, декодированным по этапу 740.

Валидатор возвращает размер только при полном совпадении; иначе возвращает 0. Он не меняет PCI config space, не вызывает `SetBarAttributes`, не отображает BAR и не выдаёт device lease. Добавлены сценарии для I/O, 32-bit MMIO, 64-bit MMIO, legacy below-1MiB и минимального 16-байтового BAR, а также некорректного формата, checksum, конца списка, диапазона, типа ресурса и трансляции.

## Проверки

- `python -m unittest tests.kernel.test_network_parser` — **76/76 PASS**. Два новых теста проверяют положительные и отрицательные случаи валидатора.
- `python tools/host/build.py --out TEMP/stage741-uefi-pci-resource` — **build_status=success**, 9 компонентов; EFI — 2 077 696 байт, SHA-256 `3309b03040a49bcf57bda4a646037b4aec28acc81662a114deb0e32bc78cbc5e`; disk image — 17 825 792 байта, SHA-256 `8fc4859d5bbb1c2818240b9c142ad6cd76a5f475cb563494d4ee851e74b3abb3`.
- `boot_test=not run by build.py`. QEMU, гостевой вызов UEFI PCI I/O protocol, передача снимка ядру, физический NIC и LAN не проверялись.

## Ограничения и следующий шаг

Этап закрывает только проверку формата и семантики одного descriptor. Он **не подключает** `GetBarAttributes()` к стартовому UEFI-модулю и не передаёт resource snapshot ядру. Это остаётся следующим шагом UI-09: получить действующие ресурсы read-only до `ExitBootServices`, привязать их к BDF/BAR и проверить handoff на гостевом сценарии. UI-09 остаётся в работе; общая интеграция сетевого стека, безопасный DMA/IOVA, IRQ, RX/TX на NIC и физическая сеть не подтверждены.

Источник формата: [UEFI Specification 2.10, EFI_PCI_IO_PROTOCOL.GetBarAttributes()](https://uefi.org/specs/UEFI/2.10/14_Protocols_PCI_Bus_Support.html#efi-pci-io-protocol-getbarattributes).

## Изменённые и созданные файлы

| Файл | Строк | Изменено относительно pre-stage snapshot | Назначение |
|---|---:|---:|---|
| `src/kernel/core/platform_dma.gsl` | 702 | +35 / −0 | GSL-валидатор одиночного UEFI QWORD resource descriptor |
| `tests/kernel/test_network_parser.py` | 2 655 | +67 / −0 | Нативные положительные и отрицательные сценарии |
| `docs/roadmap/KERNEL_ROADMAP.md` | 167 | +3 / −1 | Текущий прогресс и граница UI-09 |
| `docs/roadmap/KERNEL_CHECKLIST.md` | 913 | +1 / −1 | Текущее состояние и ссылка на этап |
| `CHANGELOG.md` | 4 731 | +6 / −0 | История этапа |
| `docs/stages/KERNEL_STAGE_741.md` | 35 | создан, 35 строк | Отчёт этапа |
| `docs/reports/control-center/UI-09-NETWORK-UEFI-RESOURCE-DESCRIPTOR-741.md` | 19 | создан, 19 строк | Запись в истории карточки Control Center |

Сборка и manifest находятся в `TEMP/stage741-uefi-pci-resource/`; они исключены из списка исходников и не заменяют гостевую приёмку.
