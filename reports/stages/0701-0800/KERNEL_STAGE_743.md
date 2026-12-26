# Этап 743 — UI-09: привязка PCI BAR lease к BDF/BAR

**Результат:** PASS для создания и проверки kernel-owned PCI BAR lease; UI-09 остаётся в работе.

## Цель

Связать аппаратный lease драйвера с конкретной функцией PCI и BAR, используя только проверенные NIC и UEFI resource registries. Syscall 86 не должен принимать неподтверждённый либо относящийся к другому BDF lease.

## Реализация

- `pci_реестр_uefi_ресурс_найти` возвращает запись BAR только после проверки NIC/UEFI registries, совпадения BDF/BAR и целостности всех границ.
- `p_register_pci_bar_for` создаёт device declaration только для живого component binding и найденного BAR. Он переносит в kernel-owned declaration маркер и компактную пару BDF/BAR. I/O диапазон ограничен 16-битным адресным пространством; MMIO выше 4 GiB закрыт до реализации безопасного mapping-контракта.
- Syscall 86 проверяет маркер и совпадение BDF lease с BDF публикуемого интерфейса до регистрации профиля.
- Native harness проверяет успешную регистрацию, отказ при чужом binding, неизвестном BDF, дубликате и подменённом BDF lease.

## Проверки

- `python -m unittest tests.kernel.test_network_parser -q`: **78/78 PASS**.
- `python tools/host/build.py --out TEMP/stage743-bdf-bound-lease`: `build_status=success`, 9 компонентов; EFI 2 085 376 байт, SHA-256 `67a6a3e7e5e280bb9e20f3680fb768f4a80e171b15550900b4e173c7cb8b62f3`; disk 17 825 792 байта, SHA-256 `a70fb5568bb9966488ec7ad096e45130c8bee05d5e022181f8b14d2348d6782c`.
- `python tools/host/qemu_acceptance.py --build TEMP/stage743-bdf-bound-lease --timeout 30`: **PASS**, QEMU 11.1.0 q35/TCG, 128 MiB; гостевая загрузка, ввод и существующий пользовательский сценарий завершились успешно.
- `test_boot.py` рассчитан на диагностические образы, которые завершают работу маркером `KERNEL: halt`; интерактивный профиль должен продолжать работу. Добавлена ранняя проверка профиля, направляющая на `qemu_acceptance.py`. Прямой запуск с desktop build теперь завершается понятной ошибкой до старта QEMU.
- QEMU acceptance не запускает NIC driver и не вызывает новую регистрацию BAR lease. Гостевое исполнение конкретно syscall 86 с полученным UEFI lease пока не подтверждено; lease-логика проверена нативным GSL harness.
- Предэтапный Office Git snapshot: `3f7feea15041ec6d9fab4d3363b7eff3591a37e3`.

## Границы

Нет драйвера NIC и привязки настоящего QEMU BAR к активному компоненту; нет MMIO mapping, Bus Master, DMA, IRQ/NIC RX/TX и физического сетевого обмена. SMP и общая K8-регрессия этим этапом не проверялись. UI-09 остаётся открытым.

## Файлы и объём

| Файл | Строк | Изменение от предэтапного snapshot |
|---|---:|---:|
| `src/kernel/core/platform_dma.gsl` | 861 | +22 / -0 |
| `src/kernel/core/platform_core.gsl` | 1130 | +45 / -0 |
| `src/kernel/core/platform_runtime.gsl` | 5119 | +5 / -1 |
| `tests/kernel/test_network_parser.py` | 2810 | +67 / -1 |
| `tests/kernel/test_boot.py` | 917 | +2 / -0 |
| `docs/stages/KERNEL_STAGE_743.md` | 44 | новый |
| `docs/reports/control-center/UI-09-NETWORK-PCI-BDF-BAR-LEASE-743.md` | 35 | новый |
| `docs/roadmap/KERNEL_ROADMAP.md` | 171 | +3 / -1 |
| `docs/roadmap/KERNEL_CHECKLIST.md` | 918 | +3 / -1 |
| `CHANGELOG.md` | 4745 | +8 / -0 |
| `work/control-center/UI-09-NETWORK-task.json` | 10 | обновлена карточка UI-09 |
| `work/control-center/UI-09-NETWORK-stage.json` | 6 | обновлена запись этапа |
