# Этап 497 — SAFE-04: неверный тип полномочия для IRQ wait

**Дата:** 21 ноября 2026 года  
**Статус:** целевой этап принят Codex; SAFE-04 остаётся в работе.

## Результат

Гостевой CPL3-сценарий проверил syscall 25 с двумя действующими, но неподходящими полномочиями:

- Port handle → `IPC_DENIED`;
- MMIO handle → `IPC_DENIED`.

Ожидание выполняется с коротким тайм-аутом, поэтому ошибочное принятие handle не зависает навсегда. Проверка продолжается после отказов; последующие IRQ-сценарии того же профиля также прошли. Ранее эти assertions уже находились в гостевом драйвере, но отдельного обязательного маркера и поля результата не было. Этап добавил явный `S497PASS`, обязательный для host-приёмки, и поле `irq_wrong_type_wait_denied=true` в JSON.

Ядро и ABI не менялись. Исправления поведения syscall 25 в этом этапе не потребовались: проверенное поведение уже соответствовало ожидаемому контракту.

## Проверка

- Предэтапный Office Git backup: `3089bcedf1f4cac8f57cde2119e27b7e73ac3521`, ветка `office/backup/stage-snapshots`.
- Сборка: `python -X utf8 tools/host/build.py --out TEMP/stage497-irq-wait-wrong-type --platform-case "ожидание-многих"` — PASS.
- QEMU: `python -X utf8 tests/kernel/test_boot.py --build TEMP/stage497-irq-wait-wrong-type --timeout 60` — PASS; QEMU 11.1, q35/TCG, 128 МиБ, 1 CPU, UEFI.
- `boot.log` содержит `S497PASS`; `platform-report.json` содержит `irq_wait.port_lease=IPC_DENIED`, `irq_wait.mmio_lease=IPC_DENIED` и `irq_wrong_type_wait_denied=true`.
- Два компонента завершены; возвращено 41 страница; faults — 0; живые device leases и IPC requests — 0; IRQ events/ACK — 1/0.
- EFI SHA-256: `672541947654ad32fd78413eb9f811646bf6fa461bb85f600e3d70fb36d58ab7`; образ SHA-256: `e05879e5cbb877e6e3ddb9077cf7a2cfca989d5044efad1fde3dcf06a4a93a16`.
- `platform-report.json` — 119 строк; `boot.log` — 158 строк.

## Ограничения

Один профиль и один CPU. Полный SAFE-04, K8, SMP и физические IRQ-устройства не проверялись. Это подтверждение классификации неверного типа handle и отсутствия блокировки в тестовом сценарии, а не доказательство всех возможных путей отзыва IRQ.

## Файлы

- Созданы: этот отчёт — 35 строк; `docs/reports/control-center/SAFE-04-IRQ-WRONG-TYPE-WAIT-497.md` — 19 строк.
- Изменения относительно предэтапного backup: `src/drivers/platform_device.gsl` — 7 добавлено; `tools/host/platform_check.py` — 4 добавлено; `CHANGELOG.md`, `docs/roadmap/KERNEL_ROADMAP.md` и `docs/roadmap/KERNEL_CHECKLIST.md` обновлены.
- Артефакты сборки и проверки: `TEMP/stage497-irq-wait-wrong-type/`.
