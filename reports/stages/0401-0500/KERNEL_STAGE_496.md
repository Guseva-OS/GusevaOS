# Этап 496 — SAFE-04: MMIO handle отклонён IRQ ACK

**Дата:** 21 ноября 2026 года
**Статус:** целевая CPL3/QEMU-приёмка пройдена; SAFE-04 остаётся открытым.

## Результат

Этап 494 проверил неверный тип PORT для syscall 26, но тип MMIO ещё не был проверен тем же гостевым сценарием. Добавлена CPL3-попытка подтвердить IRQ с действующим MMIO handle. Ожидаемый результат — `IPC_DENIED`, потому что MMIO-полномочие не должно классифицироваться как IRQ и не должно вызывать `p_device_ack` или менять маску PIC.

Гость печатает `S496PASS` только после `IPC_DENIED`. Host-приёмка требует маркер и фиксирует `irq_mmio_handle_denied_ack=true` в platform-report. ABI ядра не менялся.

## Проверка

- Предэтапный Office Git backup: `5243cd38f429c24ba1e45b52d1b44dcc3a584938`, ветка `office/backup/stage-snapshots`.
- Сборка: `python -X utf8 tools/host/build.py --out TEMP/stage496-irq-mmio-ack-denial --platform-case "ожидание-многих"` — PASS.
- QEMU: `python -X utf8 tests/kernel/test_boot.py --build TEMP/stage496-irq-mmio-ack-denial --timeout 60` — PASS.
- QEMU 11.1.0, q35/TCG, 128 МиБ, 1 CPU, UEFI; `S496PASS` присутствует, отчёт содержит `irq_mmio_handle_denied_ack=true`.
- Два компонента завершены, 41 страница возвращена, faults — 0; IRQ events/ACK — 1/0; остаточные capabilities, IPC requests, device leases и object references — 0.
- `platform-report.json` — 118 строк; `boot.log` — 157 строк.
- EFI SHA-256: `d4ed0f62e97a0e4b878135118e9106d22612bfee8a88d4115fe21cf5dde83638`. Образ SHA-256: `4c5d04c1fc118cb18c842caf8e1ea6bceb3c183149614ce8a222748a4896f344`.
- Артефакты: `TEMP/stage496-irq-mmio-ack-denial/`.

## Границы

Один профиль/CPU. Проверен неверный тип MMIO для syscall 26; полный SAFE-04, K8, SMP и реальные устройства не подтверждены.

## Файлы

- Созданы этот отчёт — 31 строка и `docs/reports/control-center/SAFE-04-IRQ-MMIO-ACK-496.md` — 20 строк.
- Изменения относительно backup: `src/drivers/platform_device.gsl` — 12 добавленных строк; `tools/host/platform_check.py` — 4 добавленные строки.
- Сводка этапа внесена в CHANGELOG, roadmap и checklist.
