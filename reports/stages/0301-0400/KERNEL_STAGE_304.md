# Этап 304 — SAFE-04: типы и некорректные handle syscall 29

**Статус: целевая CPL3/QEMU-приёмка пройдена. SAFE-04 остаётся открытым.**

## Изменение и сценарий

Расширен профиль `ожидание-многих` в `src/drivers/platform_device.gsl`. Сначала общая гостевая приёмка завершает сценарий с живым IRQ: получает и подтверждает IRQ, обрабатывает таймер и IPC. Затем компонент проверяет syscall 29:

- первый вызов с действующим Port lease возвращает `0`, повторный — `IPC_STALE`;
- первый вызов с действующим MMIO lease возвращает `0`, повторный — `IPC_STALE`;
- нулевой handle и handle со слотом вне допустимого диапазона возвращают `IPC_STALE`.

Важный порядок: Port lease нужен общей приёмке для управления устройством во время IRQ/ожидания, поэтому освобождение Port и MMIO проводится после завершения этого сценария. Ошибки CPL3-проверок входят в код выхода компонента и блокируют общий PASS.

## Приёмка

- Резерв до этапа: Office Git `backup/stage-snapshots`, commit `2370a131a6be944eebceb38121c3b4d40ed0f61a`.
- Изменённый исходник: `src/drivers/platform_device.gsl`.
- SHA-256 исходника сборки совпадает с текущим: `88b1a38720f9decd2d08fe405f88273289e876873d7ef4aa6609a59d8964fda0`.
- Сборка: `python -X utf8 tools/host/build.py --out TEMP/safe04-syscall29-handles-304 --platform-case ожидание-многих` — PASS.
- QEMU: `python -X utf8 tests/kernel/test_boot.py --build TEMP/safe04-syscall29-handles-304 --timeout 50` — PASS.
- QEMU 11.1.0, q35/TCG, 128 МиБ, 1 CPU; 2 компонента; IRQ index 2 и ACK 1; таймер index 1; IPC index 1, ответ `42005`.
- Возвращено 30 страниц; faults — 0; остаточные capabilities, IPC-запросы, device leases и ссылки на объекты — 0.
- Образ SHA-256: `5c639642b17a020e173747fad5e869fa7d25bf001540c57f9df3da0e032f6c0f`.
- Машинные данные: `TEMP/safe04-syscall29-handles-304/build-report.json`, `boot-report.json`, `platform-report.json`, `boot.log`.

## Границы

PASS подтверждает указанные случаи syscall 29 и сохранение штатного IRQ/ACK, timer и IPC до последующего освобождения Port/MMIO lease. Это один однопроцессорный профиль, не полный аудит syscall 29, не полная K8-регрессия и не проверка SMP.
