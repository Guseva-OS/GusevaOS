# Этап 495 — SAFE-04: неверный IRQ ACK сохраняет pending-событие

**Дата:** 21 ноября 2026 года
**Статус:** целевая CPL3/QEMU-приёмка пройдена; SAFE-04 остаётся открытым.

## Результат

Ранее сценарий после неправильного ACK сразу отзывал IRQ lease. Поэтому он фиксировал `IPC_STALE` на неверный sequence, но отдельно не подтверждал, что отказ сохранил исходное ожидающее событие.

Добавлено повторное ожидание IRQ через syscall 25 сразу после отказа syscall 26. CPL3 получил тот же sequence, что был доставлен первым ожиданием. Это подтверждает, что неверный ACK не очистил pending-состояние и не подтвердил событие; после проверки сценарий продолжил отзыв lease и проверки поколений.

Гостевой маркер `S495PASS` печатается только при совпадении повторного sequence с исходным. Host-приёмка требует маркер и добавляет `irq_pending_preserved_after_bad_ack=true` в platform-report. ABI ядра не менялся.

## Проверка

- Предэтапный Office Git backup: `76298dbcdf5bbdb07dcb68102b94ecfe6f9bf38a`, ветка `office/backup/stage-snapshots`.
- Сборка: `python -X utf8 tools/host/build.py --out TEMP/stage495-irq-pending-after-bad-ack --platform-case "ожидание-многих"` — PASS.
- QEMU: `python -X utf8 tests/kernel/test_boot.py --build TEMP/stage495-irq-pending-after-bad-ack --timeout 60` — PASS.
- QEMU 11.1.0, q35/TCG, 128 МиБ, 1 CPU, UEFI; `S495PASS` присутствует, JSON фиксирует `irq_pending_preserved_after_bad_ack=true`.
- Два компонента завершены, 41 страница возвращена, faults — 0; IRQ events/ACK — 1/0; остаточные capabilities, IPC requests, device leases и object references — 0.
- `platform-report.json` — 117 строк; `boot.log` — 156 строк.
- EFI SHA-256: `8200a8e35d0a69baacd0b24be7aed61514c44911b39cb0f1fad069ebe6aa9481`. Образ SHA-256: `4d93cccbcd41257459b5424b085d6c4fa1e0324ba9fad6fc8bddc00b0faa65bf`.
- Артефакты: `TEMP/stage495-irq-pending-after-bad-ack/`.

## Границы

Один профиль/CPU. Подтверждено сохранение одного ожидающего IRQ при отказе ACK с неверным sequence; полная K8, SMP и физические устройства не проверялись. SAFE-04 остаётся открытым.

## Файлы

- Созданы этот отчёт — 33 строки и `docs/reports/control-center/SAFE-04-IRQ-PENDING-AFTER-BAD-ACK-495.md` — 20 строк.
- Изменения относительно backup: `src/drivers/platform_device.gsl` — 13 добавленных строк; `tools/host/platform_check.py` — 4 добавленные строки.
- Сводка этапа внесена в CHANGELOG, roadmap и checklist.
