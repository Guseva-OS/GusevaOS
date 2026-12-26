# Этап 303 — SAFE-04: поколение действующего IRQ lease в syscall 29

**Статус: целевая CPL3/QEMU-приёмка пройдена. SAFE-04 остаётся открытым.**

## Цель и изменение

Проверить, что syscall 29 не освобождает действующий IRQ lease при подмене поколения handle, даже если номер слота совпадает. В CPL3-сценарий драйвера добавлена попытка освобождения handle с поколением, увеличенным на единицу. Ожидаемый ответ — `IPC_STALE`. Затем сценарий продолжает штатный путь с исходным handle: получает IRQ через `wait-any`, подтверждает его и проверяет последующие события таймера и IPC.

Проверка встроена в компонент и передаёт ошибку общей платформенной приёмке; поэтому общий PASS возможен только при совпадении ожидаемого `IPC_STALE` и завершении штатного IRQ/таймер/IPC пути.

## Приёмка

- Резерв до изменения: Office Git `backup/stage-snapshots`, commit `ecf8d9111a4eff611959bf6d698f1835a83246ba`.
- Изменённый исходник: `src/drivers/platform_device.gsl`.
- SHA-256 исходника в отчёте сборки и текущего файла: `a4427c3c8689f64cdc1933f8f98b4471670bb04d9ba106b63f8f0af4d5c7c459`.
- Сборка: `python -X utf8 tools/host/build.py --out TEMP/safe04-syscall29-generation-303 --platform-case ожидание-многих` — PASS.
- QEMU: `python -X utf8 tests/kernel/test_boot.py --build TEMP/safe04-syscall29-generation-303 --timeout 50` — PASS.
- Среда: QEMU 11.1.0, q35/TCG, 128 МиБ, 1 CPU.
- 2 компонента; возвращено 30 страниц; faults — 0; остаточные capabilities, IPC-запросы, device leases и ссылки на объекты — 0.
- Гостевая приёмка: IRQ index 2, подтверждение IRQ — 1; timer index 1; IPC index 1, ответ `42005`.
- SHA-256 образа: `225feac1bd36cc403f185d7773fad8337019eba74196e3afcafbd6d7e5fbbb7d`.
- Машинные данные: `TEMP/safe04-syscall29-generation-303/build-report.json`, `boot-report.json`, `platform-report.json`, `boot.log`.

## Границы

Результат подтверждает один адресный случай syscall 29 на одном CPU: устаревшее поколение того же слота получает `IPC_STALE`, после чего действующий lease остаётся пригоден для штатного IRQ/ACK пути. Это не закрывает все варианты syscall 29, весь SAFE-04, полную регрессию K8 или SMP-безопасность. Проверка не меняет рабочий стол и не подтверждает его интерактивность.
