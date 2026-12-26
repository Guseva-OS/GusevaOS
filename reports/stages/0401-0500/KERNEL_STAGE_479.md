# Этап 479 — SAFE-04: отзыв MMIO lease прекращает syscall 23/24

**Статус: целевая CPL3/QEMU-приёмка PASS.** Проверен только доступ по старому MMIO handle после его освобождения; SAFE-04 остаётся открыт.

## Изменение

После успешного освобождения MMIO lease syscall 29 драйвер повторно вызывает syscall 23 и 24 с тем же handle и исходным адресом. Оба обращения должны вернуть `IPC_DENIED`. Код возврата сохраняется в данных компонента, а `device_check` включает несовпадение в итоговый код завершения. Проверка следует после IRQ/ACK, таймера и IPC, поэтому не меняет их рабочую последовательность.

Изменён только `src/drivers/platform_device.gsl`: добавлены два вызова и две проверки. Код ядра и ABI не менялись.

## Проверка

- Предэтапный резерв Office Git: `0b5c0693cbdb27861335707839276520f32d1d70`, ветка `backup/stage-snapshots`.
- Сборка: `python -X utf8 tools/host/build.py --out TEMP/stage479-mmio-revoked-lease --platform-case ожидание-многих` — успешно.
- QEMU: `python -X utf8 tests/kernel/test_boot.py --build TEMP/stage479-mmio-revoked-lease --timeout 60` — PASS.
- QEMU 11.1.0, q35/TCG, 128 МиБ, 1 CPU. Образ SHA-256: `605ff09331c63ac2547cf9cd6b4def2af8a7d0d58a94775a24f84735fc2d7783`.
- `platform-state.bin`: оба компонента завершились со статусом 3, код завершения 0, счётчик CPL3-проверок с ошибками — 0; этап 304 до этого уже проверяет, что освобождение MMIO handle проходит.
- `platform-report.json`: возвращено 40 страниц; faults, полномочия, IPC-запросы, device leases и ссылки на объекты — 0.
- Артефакты сборки и QEMU находятся в `TEMP/stage479-mmio-revoked-lease/`.

## Ограничения

PASS подтверждает этот путь для одного CPL3/QEMU-профиля на одном CPU. Он не доказывает SMP-безопасность, полную K8-регрессию, все виды device lease или завершение SAFE-04.

## Файлы этапа

- Изменён `src/drivers/platform_device.gsl`: 7 добавленных строк, удалений нет.
- Создан `docs/stages/KERNEL_STAGE_479.md`: 30 строк.
- Создан `docs/reports/control-center/SAFE-04-MMIO-REVOKED-LEASE-479.md`: отчёт приёмки и список файлов.
- Обновлены `CHANGELOG.md`, `docs/roadmap/KERNEL_ROADMAP.md`, `docs/roadmap/KERNEL_CHECKLIST.md`.
