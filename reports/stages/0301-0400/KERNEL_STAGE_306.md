# Этап 306 — SAFE-04: некорректные handle syscall 27

**Статус: целевая CPL3/QEMU-приёмка пройдена. SAFE-04 остаётся открытым.**

## Изменение и сценарий

В профиле `ожидание-многих` драйвера `src/drivers/platform_device.gsl` добавлены две проверки включения IRQ через syscall 27:

- нулевой handle должен вернуть `IPC_STALE`;
- handle со слотом 545, который находится вне диапазона дескрипторов устройств, должен вернуть `IPC_STALE`.

Оба результата проверяются в CPL3 и при несовпадении завершают компонент с кодом проверки. После отказов профиль продолжает прежнюю штатную последовательность: включение действующего IRQ, получение события и ACK, таймер и IPC.

## Приёмка

- Резерв до этапа: Office Git `backup/stage-snapshots`, commit `73413bc1fe6f7b54f3f42eebff4d39c48dd73c64`.
- Изменённый исходник: `src/drivers/platform_device.gsl`; SHA-256 по fingerprint свежей сборки: `8c1678b9c60155fd05e01af86e440dcc05873c9eea08e91cf7b8e3c6bc586b11`.
- Сборка: `python -X utf8 tools/host/build.py --out TEMP/safe04-syscall27-invalid-handles-306 --platform-case ожидание-многих` — PASS.
- QEMU: `python -X utf8 tests/kernel/test_boot.py --build TEMP/safe04-syscall27-invalid-handles-306 --timeout 50` — PASS.
- Среда: QEMU 11.1.0, q35/TCG, 128 МиБ, 1 CPU; два компонента.
- Диагностические строки включают `S27PASS` и `SAFE04_PORT297`; IRQ events = 1, ACK = 1; таймер и IPC с ответом `42005` прошли.
- Возвращено 30 страниц; faults — 0; остаточные capabilities, IPC-запросы, device leases и ссылки на объекты — 0.
- SHA-256 образа: `add3e369bfa73b5c57c7eb8d76621dce51a89236e16889bedf9d068b9b7b6978`.
- Машинные данные: `TEMP/safe04-syscall27-invalid-handles-306/build-report.json`, `boot-report.json`, `platform-report.json`, `boot.log`.

## Границы

Результат подтверждает только эти два отказа и продолжение целевого IRQ/таймер/IPC-профиля на одном CPU. Полный аудит syscall 27, конкурентные гонки, SMP и полная K8-регрессия не проверялись.
