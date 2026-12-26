# Этап 494 — SAFE-04: неверный тип handle в IRQ ACK

**Дата:** 21 ноября 2026 года
**Статус:** целевая CPL3/QEMU-приёмка пройдена; SAFE-04 остаётся открытым.

## Результат

Syscall 26 ранее разрешал любой handle, прошедший `p_device_resolve`, вызвать `p_device_ack`. Для живого PORT lease ACK не происходил, но отказ классифицировался как `IPC_STALE`, то есть неверный тип ресурса выдавался за недействительный handle.

Исправлена диспетчеризация syscall 26: для разрешённого handle ядро читает тип выданного ресурса. Неверный тип теперь даёт `IPC_DENIED`; только IRQ lease доходит до ACK и снятия маски PIC. Отсутствующий или устаревший handle по-прежнему даёт `IPC_STALE`.

Гостевой CPL3-сценарий передаёт действующий Port handle в syscall 26 и требует `IPC_DENIED`; маркер `S494PASS` печатается только после результата. Host-приёмка требует маркер. ABI не менялся.

## Проверка

- Предэтапный Office Git backup: `c4c844c4605fce55ee449c921e814cde85f1a340`, ветка `office/backup/stage-snapshots`.
- Сборка: `python -X utf8 tools/host/build.py --out TEMP/stage494-wrong-type-irq-ack --platform-case "ожидание-многих"` — PASS.
- QEMU: `python -X utf8 tests/kernel/test_boot.py --build TEMP/stage494-wrong-type-irq-ack --timeout 60` — PASS.
- QEMU 11.1.0, q35/TCG, 128 МиБ, 1 CPU, UEFI; гостевой `S494PASS` присутствует.
- Два компонента завершены, 41 страница возвращена, faults — 0; IRQ events/ACK — 1/0; остаточные capabilities, IPC requests, device leases и object references — 0.
- `platform-report.json` — 116 строк; `boot.log` — 155 строк.
- EFI SHA-256: `d7192873160dea2f6c32c894ab5af0abcc83e5fc7f97980a19e24dd9cf990c44`. Образ SHA-256: `9647bf167f0144b8433c7255912a2cff31a4a1996fc3e5563de95ef81f9383ff`.
- Артефакты: `TEMP/stage494-wrong-type-irq-ack/`.

## Границы

Один профиль/CPU. Проверены неверный тип для syscall 26 и сохранённый адресный IRQ-сценарий этой сборки; полный SAFE-04, K8, SMP и реальные устройства не подтверждены.

## Файлы

- Созданы этот отчёт — 33 строки и `docs/reports/control-center/SAFE-04-IRQ-WRONG-TYPE-ACK-494.md` — 19 строк.
- Изменения относительно backup: `src/drivers/platform_device.gsl` — 13 строк; `src/kernel/core/platform_runtime.gsl` — 12 добавлено, 7 удалено; `tools/host/platform_check.py` — 3 строки.
- Сводка этапа добавлена в CHANGELOG, roadmap и checklist.
