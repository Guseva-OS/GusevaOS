# Этап 483 — SAFE-04: верхняя граница аргумента Port I/O syscall 21/22

**Статус: целевая CPL3/QEMU-приёмка PASS.** Проверено чтение и запись однобайтового диапазона у предела `u64`; SAFE-04 остаётся открытым.

## Изменение

CPL3-драйвер с действующим однобайтовым Port lease вызывает syscall 21 и 22 с адресом `U64_MAX`, который лежит вне выданного lease. Оба вызова возвращают `IPC_DENIED`; guest assertions подтверждены в QEMU. Runtime выполняет IN/OUT только после успешного `p_device_access`.

Изменён только `src/drivers/platform_device.gsl`: добавлены два вызова и две проверки. Код ядра и ABI не менялись.

## Проверка

- Предэтапный Office Git backup: `b3adb3c1944680bfa9966c5caeaca817972389bb`, ветка `backup/stage-snapshots`.
- Сборка: `python -X utf8 tools/host/build.py --out TEMP/stage483-port-address-overflow --platform-case ожидание-многих` — PASS.
- QEMU: `python -X utf8 tests/kernel/test_boot.py --build TEMP/stage483-port-address-overflow --timeout 60` — PASS.
- QEMU 11.1.0, q35/TCG, 128 МиБ, 1 CPU. SHA-256 образа: `77026c3c31503a5c3bcacd986b2ec410b09f9993e25b0dc4c455d0596d465684`.
- Оба компонента завершились со статусом 3 и кодом 0; CPL3 assertion failures и faults — 0.
- Возвращено 40 страниц; полномочия, IPC-запросы, device leases и ссылки на объекты после очистки — 0.
- Артефакты: `TEMP/stage483-port-address-overflow/`.

## Ограничения

PASS подтверждает отказ для экстремального адреса вне lease в одном профиле на одном CPU. Он не изолирует арифметическую ветку переполнения `p_device_access` и не является полным аудитом Port I/O, SAFE-04, K8 или SMP.

## Файлы этапа

- `src/drivers/platform_device.gsl`: 7 добавленных строк, удалений нет.
- Созданы номерной отчёт и отчёт Центра разработки.
- Обновлены `CHANGELOG.md`, `docs/roadmap/KERNEL_ROADMAP.md`, `docs/roadmap/KERNEL_CHECKLIST.md`.
