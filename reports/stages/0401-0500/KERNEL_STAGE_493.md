# Этап 493 — SAFE-04: IRQ handle не авторизует port-I/O

**Дата:** 21 ноября 2026 года
**Статус:** целевая CPL3/QEMU-приёмка пройдена; SAFE-04 остаётся открытым.

## Результат

В сценарий отзыва IRQ lease до ACK добавлена проверка port-I/O после повторной выдачи IRQ lease. Старое поколение и новый IRQ handle отдельно переданы syscall 21 (чтение) и syscall 22 (запись). Все четыре операции должны вернуть `IPC_DENIED`: право на IRQ не является правом PORT, даже когда слот повторно использован. Для записи использован допустимый байт `255`, поэтому при ошибочной авторизации syscall выполнил бы вывод и вернул успех; ожидаемый отказ означает, что запись не произошла.

Гостевой маркер `S493PASS` выдаётся только после четырёх отказов; host-проверка требует этот маркер. ABI ядра не менялся: расширена адресная CPL3-приёмка и её проверка.

## Проверка

- Предэтапный Office Git backup: `027127e8635ed82f5bdcf937034caf7244c47996`, ветка `office/backup/stage-snapshots`.
- Сборка: `python -X utf8 tools/host/build.py --out TEMP/stage493-irq-port-io-denial --platform-case "ожидание-многих"` — PASS.
- QEMU: `python -X utf8 tests/kernel/test_boot.py --build TEMP/stage493-irq-port-io-denial --timeout 60` — PASS.
- QEMU 11.1.0, q35/TCG, 128 МиБ, 1 CPU, UEFI; гостевой `S493PASS` присутствует.
- Два компонента завершены, 41 страница возвращена, faults — 0; IRQ events/ACK — 1/0; остаточные capabilities, IPC requests, device leases и object references — 0.
- `platform-report.json`: `irq_handles_denied_port_io=true`, 116 строк. `boot.log`: 154 строки.
- EFI SHA-256: `32ec5fbb7b7969ae1b2a10cd2bdfcb6f916f6f989da6e74e05681b3289ef1ea1`. Образ SHA-256: `47edfb2f29f6672c36abb77ac27719f752890a446029caab2d68b420ee6fdd6d`.
- Артефакты: `TEMP/stage493-irq-port-io-denial/`.

## Границы

Это один адресный профиль на одном CPU. Он подтверждает разделение типа полномочия IRQ и port-I/O для старого и нового handle в проверенном пути. Полный SAFE-04, K8, SMP и реальные устройства не подтверждены.

## Файлы

- Добавлены этот отчёт — 31 строка и `docs/reports/control-center/SAFE-04-IRQ-PORT-IO-493.md` — 20 строк.
- В рамках этапа: `src/drivers/platform_device.gsl` — 29 добавленных строк; `tools/host/platform_check.py` — 3 добавленные строки.
- Сводные изменения: `CHANGELOG.md`, `docs/roadmap/KERNEL_ROADMAP.md`, `docs/roadmap/KERNEL_CHECKLIST.md`.
