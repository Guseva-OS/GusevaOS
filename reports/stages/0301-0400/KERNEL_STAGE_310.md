# Этап 310 — SAFE-04: гостевые границы таймера syscall 69/70

**Статус: принят в целевом CPL3/QEMU-сценарии. SAFE-04 остаётся открытым.**

## Изменение

В активный сценарий `ожидание_многих_приёмка` файла `src/drivers/platform_device.gsl` добавлены проверки:

- syscall 69 с нулевой задержкой обязан вернуть `IPC_BAD_MESSAGE` и не создавать объект таймера;
- syscall 70 с handle поколения `generation + 1` и с нулевым handle обязан вернуть `IPC_STALE`;
- после отказов исходный таймер должен отмениться с кодом `0`;
- повторная отмена того же handle обязана вернуть `IPC_STALE`.

Результаты проверяются через общий `device_check`: несоответствие не позволяет гостевому профилю выдать маркер успешного завершения. После этих проверок тот же запуск продолжает IRQ/ACK, ожидание таймера, IPC и очистку.

## Приёмка

- Резерв до изменений: Office Git `backup/stage-snapshots`, commit `b9332c0abb88c0cc89ce4cf861b6fcc2109ae092`.
- Изменённый исходник: `src/drivers/platform_device.gsl`; SHA-256 `4ac88ea745217183b151c167668a5359a11b465bb1ba52d98aa2d5bcf898f0a4`.
- Сборка: `python -X utf8 tools/host/build.py --out TEMP/safe04-timer-syscalls-310 --platform-case ожидание-многих` — успешна.
- QEMU: `python -X utf8 tests/kernel/test_boot.py --build TEMP/safe04-timer-syscalls-310 --timeout 50` — PASS.
- Конфигурация: QEMU 11.1.0, q35/TCG, 128 МиБ, 1 CPU. Журнал содержит `IRQ05:TIMER`, результаты wait-any IRQ=2, timer=1, IPC=1 и `PLATFORM: common execution IPC resources devices verified`.
- Итог: 2 компонента, 30 страниц возвращено, faults=0, живые capabilities/IPC requests/device leases/object references=0; IRQ events/ACK=1/1, IPC reply=`42005`.
- SHA-256 образа: `81b1c28dd543d67f7cf8bc22b45969fcf44e951d93f10b1b9cc75f603675b88a`.
- Артефакты: `TEMP/safe04-timer-syscalls-310/build-report.json`, `boot-report.json`, `platform-report.json`, `boot.log`.

## Границы

Проверены только указанные входы syscall 69/70 и их влияние на один активный таймер в однопроцессорном гостевом профиле. Не проверялись гонки SMP, полный аудит таймеров, полная K8-регрессия и остальные непокрытые syscall. Этап не закрывает SAFE-04 или IRQ-05 целиком.
