# Этап 746 — UI-09: lease-bound read-only MMIO32

**Дата:** 27 ноября 2026 года  
**Статус:** PASS в целевом QEMU-профиле; UI-09 остаётся в работе.

## Цель

Добавить самый узкий путь чтения регистра NIC: одно 32-битное чтение из первой уже отображённой страницы BAR, только при действующей device lease владельца.

## Изменения

- GSL compiler получил kernel-only intrinsic `mmio_read32` (синоним `прочитать_mmio32`), генерирующий один `volatile movl` с memory clobber. Он не доступен user-action.
- Syscall 91 принимает `(lease_handle, physical_mmio_address, 0)`, разрешает только активный handle его владельца и MMIO-ресурс, проверяет 4-byte alignment и ограничивает чтение первой UC mapped BAR page. Записи нет.
- Гостевой acceptance читает E1000 STATUS по BAR0+0x8 и проверяет отказы на невыровненный адрес, следующую неотображённую страницу и вызов от чужого владельца.
- ABI справочник документирует вызов и его ограничения.

## Проверки

- `python -m unittest tests.kernel.test_network_parser tests.compiler.test_ports -q` — **83/83 PASS** (78 сетевых parser/runtime tests + 5 compiler port/MMIO tests).
- `python -m py_compile src/compiler/bootstrap-python/gslc.py tools/host/build_impl.py tools/host/qemu_acceptance.py` — **PASS**.
- `python tools/host/build.py --platform-case network-pci-lease --out TEMP/stage746-mmio-read32` — **PASS**, EFI 1 501 696 байт, SHA-256 `0c496864201934509c490e623f4896ce20d2b617aab14b690c17ae2ca86d26d9`; disk 17 825 792 байта, SHA-256 `5015ad7051e70672c5c574098a6d87e0ef3c4d17c095c44ab723a2d425866afb`.
- QEMU 11.1 q35/TCG, 128 MiB, 1 CPU — **PASS**. E1000 STATUS прочитан как `0x80080783`; unaligned=`IPC_DENIED`, BAR+4096 (страница без mapping)=`IPC_DENIED`, чужой владелец=`IPC_STALE`.
- Обычный desktop build/QEMU acceptance — **PASS**, образ SHA-256 `d50da1ee17a21b6d883b31de1dda08990d6f5a47439c7692b6867d6e0dd0dcea`.
- Предэтапный Office Git snapshot: `89badc3f2b1597be883f780fb136e1fc355e6bad`.

## Границы результата

Guest acceptance вызывает dispatcher helper напрямую из kernel test action; это не доказательство исполнения пользовательского CPL3-драйвера через `int 0x80`. Не выполнялись запись в NIC-регистры, PCI Bus Master, DMA, RX/TX, LAN, физическая NIC, SMP или общая K8-регрессия. Проверен только один read-only регистр QEMU e1000 и три отказных границы.

## Артефакты

- `TEMP/stage746-mmio-read32/platform-report.json`, `boot-report.json`, `qemu-acceptance.out`.
- Обычная desktop проверка: `TEMP/stage746-normal/qemu-acceptance.out`.
- Отчёт UI-09 (материал в рабочем архиве).
