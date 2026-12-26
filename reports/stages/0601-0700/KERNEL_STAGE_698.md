# Этап 698 — UI-09: ядровой Ethernet/IPv4/UDP шлюз

**Статус:** GSL-модуль компилируется в штатной сборке; функция не подключена к RX/TX. Гостевая проверка не выполнялась, UI-09 остаётся открытым.

## Сделано

- Добавлен `src/kernel/core/platform_network.gsl` с ограниченным разбором Ethernet II / IPv4 / UDP.
- Проверяются тип Ethernet-кадра, IPv4 version/IHL/total length, пределы памяти, отсутствие IPv4 reserved/MF/fragment-offset bits, IPv4 header checksum, UDP length и checksum (если поле ненулевое).
- Ограничен размер входного кадра 1518 байт. Метаданные передаются вызывающему коду только после успешной проверки; при отказе результатный блок не меняется.
- Модуль включён в штатный GSL prelude и состав платформенного harness.

## Сборка и ограничения

- Команда: `python tools/host/build.py --out TEMP/stage698-net-udp-parser`.
- `build_status=success`, `platform_case=рабочий-стол`, `platform_count=9`, `boot_test=not run by build.py`.
- EFI: 1 982 976 байт; SHA-256 `c8a2c6823966d7c7fe2d5bf4458e8af8bcc10b40a3045d8c397491d1393b197b`. Образ: SHA-256 `ec3252b81a2ce5af718e6ff7b7c8ccc0a091e0168d65c53626723087181e30ca`.
- Build report: 237 строк; SHA-256 исходника `src/kernel/core/platform_network.gsl`: `fd8dc3fdeb6811e591073bb65f1222594a3641e6b1efdf3717680ff62bc8fb87`.
- Гостевой запуск, QEMU, NIC RX/TX и физическое оборудование не проверялись. Наличие компилируемого parser не означает, что ОС принимает или отправляет сетевые пакеты.
- Ещё необходимы: production DMA buffers/IOVA и очистка, driver binding и BAR/IRQ leases, NIC-драйвер выбранного устройства, ограниченная очередь кадров, подключение parser к приёму и сетевой службе. Удалённый агент и аутентификация не реализованы.
- Флешка не менялась; её подготовка отложена до появления работающего сетевого пути, как указал пользователь.

## Файлы

- `src/kernel/core/platform_network.gsl` — новый parser; 130 строк.
- `tools/host/build_impl.py` — включён модуль; 746 строк, +1/−1.
- `tests/kernel/test_platform.py` — список модулей harness; 1589 строк, +1/−1; тесты не запускались.
- `docs/architecture/PLATFORM_DEVICE_INVENTORY.md` — реализованная граница; 38 строк, +2/−0.
- `docs/roadmap/KERNEL_CHECKLIST.md` — UI-09; 909 строк, +1/−1.
- `docs/roadmap/KERNEL_ROADMAP.md` — этап; 120 строк, +2/−0. `CHANGELOG.md` — 4450 строк, +5/−0.
- `docs/stages/KERNEL_STAGE_698.md` — отчёт этапа; 35 строк.
- `docs/reports/control-center/UI-09-NETWORK-UDP-GATE-698.md` — отчёт CRM, 9 строк.
- `work/control-center/UI-09-NETWORK-stage.json` — запись этапа, 6 строк.
- `TEMP/stage698-net-udp-parser/build-report.json` — 237 строк; `BOOTX64.EFI` — 1 982 976 байт; промежуточные файлы компиляции.

Предэтапный Office Git snapshot: `848060c554182e30e8d81540f3175af754a0afae`.
