# Этап 302 — SAFE-04: отказы syscall 29 для device lease

**Статус: целевая CPL3/QEMU-приёмка пройдена. SAFE-04 остаётся открытым.** Проверены отказ чужому владельцу и повторное освобождение устаревшего handle в одном профиле.

## Что изменено

- Издатель выдаёт зарегистрированный device lease соседнему компоненту и до передачи пробует освободить его сам. Ядро отвечает `IPC_STALE`, поскольку текущий компонент не является владельцем lease.
- После этого handle передаётся соседу через IPC. Сосед успешно освобождает собственный lease (`0`), повторный вызов с тем же handle получает `IPC_STALE`, затем сосед завершает обычный IPC-ответ.
- Проверки сохраняют первую ошибку в данных компонентов и передают её через код завершения; общий платформенный сценарий не принимает компонент, если проверка не совпала.

## Приёмка

- Резерв до этапа: Office Git `backup/stage-snapshots`, SHA `ae7a0379daa8045767a47fca66d7762f1428b794`.
- Каноническая папка и единственные изменённые исходники: `src/drivers/platform_device.gsl`, `src/drivers/platform_worker.gsl`.
- Сборка: `python -X utf8 tools/host/build.py --out TEMP/safe04-syscall29-302 --platform-case ожидание-многих` — PASS.
- QEMU: `python -X utf8 tests/kernel/test_boot.py --build TEMP/safe04-syscall29-302 --timeout 50` — PASS.
- QEMU 11.1.0, q35/TCG, 128 МиБ, 1 CPU. Завершились 2 компонента; штатные IRQ, таймер и IPC продолжили работу.
- Возвращено 30 страниц; faults, остаточные capabilities, IPC-запросы, device leases и ссылки на объекты — 0.
- SHA-256 образа: `af830fc065c3bd31f4209a87a1d5ee87af200611e6948950dd7b3b9eaa44e325`.
- Fingerprint сборки: `platform_device.gsl` — `e06d3918433dbb8d1e2df480b0d0c8addfefcf45ae362e1cc33f7af93284f1ad`; `platform_worker.gsl` — `68339e34fc218674112f356e4cac13a294a69172540fc69eae4b06cf6d14a156`.
- Машинные отчёты: `TEMP/safe04-syscall29-302/boot-report.json`, `platform-report.json`, `build-report.json` и `boot.log`.

## Границы

PASS относится к одному CPL3-сценарию и одному CPU. Он подтверждает, что чужое и повторное освобождение не помешало законному освобождению и последующему IPC. Он не закрывает все случаи syscall 29, весь SAFE-04, полную K8-регрессию или SMP.
