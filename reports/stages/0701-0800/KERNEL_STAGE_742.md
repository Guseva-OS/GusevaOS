# Этап 742 — UI-09: UEFI PCI BAR snapshot handoff

**Статус:** PASS для ограниченного read-only resource inventory/handoff в QEMU. UI-09 остаётся в работе.

## Цель

Передать ядру безопасное описание PCI BAR ресурсов NIC, полученное через UEFI до `ExitBootServices`, чтобы NET-00 мог опираться на сведения платформы, а не на предположительное декодирование PCI BAR. Этап не включает сетевой драйвер, отображение BAR, Bus Master, DMA или передачу пакетов.

## Реализация

- `src/boot/uefi/x86_64/uefi_entry.S`: перечисление PCI I/O handles ограниченного размера, фильтрация сетевого class code, read-only `GetLocation`/`Pci.Read`/`GetBarAttributes`, освобождение буферов UEFI и формирование ограниченного статического registry до выхода из Boot Services. Ошибки, неизвестные/неполные descriptors и переполнение помечают снимок невалидным.
- `src/kernel/core/kernel.gsl`: передача адреса и размера снимка в platform initialization.
- `src/kernel/core/platform_dma.gsl`: fail-closed проверка заголовка, размеров, End Tag/checksum, resource type/translation, BDF/BAR, диапазонов и полноты ожидаемого набора BAR.
- `tests/kernel/test_network_parser.py`: проверки допустимых представлений диапазона, malformed boundary, неполного реестра, несовпадающих BDF/BAR и повреждённого заголовка.

В наблюдавшемся QEMU/EDK2 профиле `GetBarAttributes()` представлял `AddrRangeMax` как длину минус один. Валидатор принимает эту форму и стандартную inclusive endpoint форму лишь при согласованном base/length и точном соответствии аппаратному BAR aperture; это совместимость с проверенным профилем, а не заявление о поведении всех реализаций UEFI.

## Проверки

- `python -m unittest tests.kernel.test_network_parser`: **77/77 PASS**.
- Сборка: `python tools/host/build.py --out TEMP/stage742-uefi-pci-capture`; `build_status=success`, 9 компонентов. EFI — 2 083 840 байт, SHA-256 `9dc983637ae6aa4724276eac3e18dc9aeabc42941625e0354afec4a5950b502c`; disk — 17 825 792 байта, SHA-256 `6727713d09505c50bc63e7d2b761af8c72b04591f3df95adeb37afec22e04afb`. Сборщик сообщает `boot_test=not run by build.py`; гостевая проверка была проведена отдельно.
- QEMU 11.1.0, q35/TCG, 128 MiB, 1 vCPU, e1000: `BOOT: UEFI PCI NIC BAR resource snapshot captured`; PCI inventory нашёл 6 функций и оставил Bus Master выключенным; ошибок 0; ядро сообщило `PCI-UEFI: captured descriptors=2`, `PCI-UEFI: NIC BAR descriptors=2`, `PCI-UEFI: read-only resource snapshot verified against NIC BDF/BAR`, затем `KERNEL: ready`. Исключений и `BOOT: FAILED` нет.

## Границы результата

Не подтверждены NIC-драйвер и владение ресурсами, MMIO mapping/lease, безопасный DMA allocator/teardown, RX/TX, IPv4/UDP, обмен по LAN, физическая NIC, SMP и общая регрессия. QEMU-сценарий доказывает только read-only capture и его handoff/валидацию на указанном однопроцессорном профиле.

Этапный backup перед началом: Office Git snapshot `554e929b6b0096e021e3421e255d7b6be4c88122`.

Источники протокола: [UEFI 2.10 PCI Bus Support](https://uefi.org/specs/UEFI/2.10/14_Protocols_PCI_Bus_Support.html), [EDK2 PciIo.h](https://raw.githubusercontent.com/tianocore/edk2/master/MdePkg/Include/Protocol/PciIo.h).
