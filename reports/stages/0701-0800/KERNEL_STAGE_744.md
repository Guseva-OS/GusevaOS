# Этап 744 — UI-09: гостевая приёмка PCI BAR lease

**Результат:** PASS для ограниченного QEMU-сценария регистрации и отзыва BAR lease. Карточка UI-09 остаётся в работе.

## Цель

Проверить на гостевой системе, что доверенный UEFI BAR snapshot может породить lease, закреплённый за объявленной привязкой сетевого драйвера, что соседний компонент не получает тот же ресурс, а отозванная ручка перестаёт разрешаться.

## Изменения

- Передача UEFI PCI resource snapshot подключена от `kernel.gsl` к `platform_acceptance_run`.
- Добавлен целевой профиль `network-pci-lease`: три тестовых компонента представляют менеджер ресурсов, заявленный сетевой драйвер и посторонний компонент.
- Проверяется полномочие `network_driver` для binding 113, целостность обоих реестров, обнаружение NIC BAR по BDF 512/BAR 0, создание lease, отказ чужой выдачи и отклонение устаревшей ручки после revoke.
- `build_impl.py` создаёт изолированную политику целевого профиля; `qemu_acceptance.py` подключает QEMU e1000 с ограниченной user-сетью, проверяет trace, runtime PMM bitmap и сохраняет отдельный platform report.
- Во время реализации гостевой прогон выявил, что динамический ID экземпляра нельзя использовать вместо доверенного binding. Путь исправлен: binding берётся из выбранной записи манифеста, а ID остаётся адресатом lease API.

## Проверки

- `python -m unittest tests.kernel.test_network_parser -q`: **78/78 PASS**.
- `python -m py_compile tools/host/build_impl.py tools/host/qemu_acceptance.py`: **PASS**.
- `python tools/host/build.py --platform-case network-pci-lease --out TEMP/stage744-pci-lease-probe`: **build_status=success**, 3 тестовых компонента; EFI 1 496 064 байта, SHA-256 `c27f72b35c00a5702f761417e40eff98d8dda0cfb37063e0003917aa2b61cf12`; disk 17 825 792 байта, SHA-256 `4bddb1a0dcf6cae6f00c03014af296c5bde521378aaf5ea79af30b4cb2d60eef`.
- `python tools/host/qemu_acceptance.py --build TEMP/stage744-pci-lease-probe --timeout 60`: **PASS**, QEMU 11.1.0 q35/TCG, 128 MiB, 1 CPU. Гость подтвердил binding 113, действующий lease `66049`, `IPC_DENIED` для чужого компонента, stale resolve `32`; шесть PCI-функций оставлены с Bus Master выключенным, readback errors=0. PMM bitmap и четыре live pages сверены с QMP.
- Предэтапный Office Git snapshot: `ad5b71fb2428f945c6bcdb3c880a36af730a7e66`.

## Границы

Это проверка UEFI inventory → kernel-owned declaration → resource lease/revoke. NIC-драйвер не исполнялся как CPL3-приложение; регистры NIC не использовались; Bus Master и DMA не включались; пакеты RX/TX и LAN не проверялись. Три запущенных тестовых worker-компонента не являются драйверной приёмкой; общий platform worker acceptance для этого профиля не заявляется. Не проверялись SMP, физическая NIC и общая K8-регрессия. UI-09 остаётся открытым.

## Файлы и объём

Изменения к предэтапному Office snapshot; отчётные строки берутся по готовому рабочему файлу.

| Файл | Строк | Изменение |
|---|---:|---:|
| `src/kernel/core/kernel.gsl` | 1804 | +1 / -1 |
| `src/kernel/core/platform_acceptance.gsl` | 1941 | +57 / -3 |
| `tools/host/build_impl.py` | 750 | +6 / -2 |
| `tools/host/qemu_acceptance.py` | 5042 | +52 / -3 |
| `docs/stages/KERNEL_STAGE_744.md` | 45 | новый |
| `docs/reports/control-center/UI-09-NETWORK-PCI-LEASE-QEMU-744.md` | 20 | новый |
| `docs/roadmap/KERNEL_ROADMAP.md` | — | обновлена актуальная точка и история |
| `docs/roadmap/KERNEL_CHECKLIST.md` | — | обновлена актуальная точка и история |
| `CHANGELOG.md` | — | добавлена запись этапа |
| `work/control-center/UI-09-NETWORK-task.json` | — | локальная карточка обновлена, статус «В работе» |
| `work/control-center/UI-09-NETWORK-stage.json` | — | локальная история этапа обновлена |
