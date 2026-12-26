# Этап 490 — SAFE-04: отзыв IRQ lease до подтверждения события

**Дата:** 21 ноября 2026 года  
**Статус:** целевой этап принят Codex; SAFE-04 остаётся в работе.

## Результат

В гостевом CPL3/QEMU-сценарии проверен отзыв IRQ lease после доставки события, но до ACK:

- IRQ доставлен через ожидание нескольких источников, событие намеренно оставлено неподтверждённым.
- Освобождение lease успешно; ACK и повторное ожидание по старому handle возвращают `IPC_STALE`.
- Повторная выдача ресурса компоненту создаёт новое поколение handle. Старый ACK и после повторной выдачи остаётся `IPC_STALE`; новый lease освобождён.
- Итоговое состояние: IRQ events/ACK — 1/0; живых device leases, IPC-запросов, capabilities и object references нет.

В гостевой программе маркер `SAFE04_IRQ_REVOKE_PASS` печатается только после прохождения всех проверок отзыва/повторной выдачи. В `tools/host/platform_check.py` совместимость с замороженным валидатором ограничена этим профилем и этим маркером: проверка допускает ноль ACK в данном сценарии, затем независимо проверяет снимок гостевого состояния на `events >= 1` и `ACK == 0`. В отчёте верхний и вложенный счётчики ACK синхронизированы с фактическим снимком.

## Проверка

- Предэтапный Office Git backup: `f052ba03b613003237b574c3b73f417a488eefb7` (`backup/stage-snapshots`), метка `490 — отзыв IRQ lease с неподтверждённым событием`.
- Сборка: `python -X utf8 tools/host/build.py --out TEMP/stage490-irq-release-pending --platform-case ожидание-многих` — PASS.
- QEMU: `python -X utf8 tests/kernel/test_boot.py --build TEMP/stage490-irq-release-pending --timeout 60` — PASS; QEMU 11.1/q35/TCG/128 МиБ/1 CPU, UEFI.
- 2 компонента, 2 запуска, 41 страница возвращена, faults=0; остаточные capabilities/IPC requests/device leases/object references — 0.
- Гостевой маркер `SAFE04_IRQ_REVOKE_PASS`; в `platform-report.json`: `irq_events=1`, `irq_acknowledgements=0`, `wait_any.irq_acknowledged=0`, `irq_revoke_before_ack=true`.
- SHA-256 EFI: `a21a9ecf046c11cdc94e3f6afb5eea397d27ce73fe0fd9437db0b1e1f306f9ea`; образ: `a7d498101f27830c00c56b6f15be9da7733319291be9aac15f2265740e603380`.
- Артефакты: `TEMP/stage490-irq-release-pending/`; `platform-report.json` — 113 строк, `boot.log` — 151 строк, EFI — 1 303 552 байта, диск — 17 825 792 байта.

## Границы

Проверен один адресный профиль на одном CPU. Это не закрывает весь SAFE-04, полную K8-регрессию, SMP и работу на физическом оборудовании. ABI не расширялся; общая политика IRQ не менялась.

## Файлы и объём

Созданы: этот отчёт этапа — 33 строки; `docs/reports/control-center/SAFE-04-IRQ-LEASE-REVOKE-PENDING-490.md` — 25 строк. Изменены относительно предэтапного backup: `src/drivers/platform_device.gsl` (+20/−3 строки), `tools/host/platform_check.py` (+47/−1), `CHANGELOG.md` (+5), `docs/roadmap/KERNEL_ROADMAP.md` (+1/−1) и `docs/roadmap/KERNEL_CHECKLIST.md` (+1/−1).
