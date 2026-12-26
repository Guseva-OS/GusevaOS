# Этап 298 — SAFE-04: типизированное ожидание IRQ, syscall 25

**Статус: PASS в целевом QEMU-профиле. SAFE-04 остаётся в работе.**

`p_wait_for` раньше разрешал передать любой действующий дескриптор device lease в ветвь ожидания прерывания. Добавлена проверка типа выданного ресурса: ожидание принимается только для IRQ lease; дескрипторы Port и MMIO немедленно возвращают `IPC_DENIED`. Проверка срока ожидания сохраняет отказ `IPC_BAD_MESSAGE` при значении больше 100.

## Приёмка

- В CPL3-профиле `ожидание-многих`: Port lease → `IPC_DENIED`; MMIO lease → `IPC_DENIED`; действующий IRQ lease остаётся рабочим; timeout 101 → `IPC_BAD_MESSAGE`.
- QEMU 11.1.0, q35/TCG, 128 МиБ, 1 CPU; два компонента завершились штатно, 30 страниц возвращено, faults и остаточные полномочия/запросы/device leases/object references — 0.
- Сборка: `python tools/host/build.py --out TEMP/safe04-irq-wait-298 --platform-case ожидание-многих`.
- QEMU: `python tests/kernel/test_boot.py --build TEMP/safe04-irq-wait-298 --timeout 50` — PASS.
- SHA-256 образа: `6c0131d7aa8538095e52c7f3537f2ba78496ef23b3a6209f648e8a2c7c7e9cd8`.
- Машинный отчёт: `platform-report.json` (материал в рабочем архиве).

## Границы

Это целевая проверка вида lease для syscall 25 на одном CPU в QEMU. Она не закрывает SAFE-04, не является SMP-проверкой и не подтверждает все публичные syscall или полную регрессию K8. Менялся профиль ядра; интерактивный образ рабочего стола `TEMP/demo-active` не пересобирался и его экран не изменился.
