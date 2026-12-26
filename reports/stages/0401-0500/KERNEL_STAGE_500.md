# Этап 500 — SAFE-04: каскад PIC при нескольких IRQ lease

**Дата:** 21 ноября 2026 года  
**Статус:** адресный CPL3/QEMU-сценарий принят; SAFE-04 остаётся в работе.

## Результат

Добавлен отдельный профиль `safe04-irq-cascade`. В гостевой системе одному CPL3-компоненту выданы IRQ10 и IRQ11; обе линии активированы через syscall 27. После освобождения IRQ10 линия IRQ11 осталась действующей, биты маски ведомого PIC показали `247` (IRQ10 закрыт, IRQ11 открыт), а каскад IRQ2 на ведущем PIC остался открыт (`251`). После освобождения последнего lease маски стали `255/255`: ведомые линии и каскад замаскированы. Затем CPL3-компонент штатно завершился; faults — 0, освобождено 10 страниц.

Механизм маскирования не менялся: этап проверяет ранее реализованное поведение `p_device_destroy`/`p_pic_mask` при двух одновременно активных линиях ведомого PIC.

## Проверка

- Предэтапный снимок Office Git: `cc3f8efdf058f41ac69e032fa167b5b75424d31e`, ветка `office/backup/stage-snapshots`, метка «500 — SAFE-04, каскад PIC при нескольких IRQ lease».
- Сборка: `python -X utf8 tools/host/build.py --platform-case safe04-irq-cascade --out TEMP/stage500-safe04-irq-cascade` — PASS.
- QEMU: `python -X utf8 tools/host/qemu_acceptance.py --build TEMP/stage500-safe04-irq-cascade --timeout 90 --ram 128` — PASS; QEMU 11.1.0, q35/TCG, UEFI, 128 МиБ, 1 CPU; гость штатно остановлен.
- Гостевой маркер `SAFE-04-500PASS`; host-проверка отдельно сверила биты IRQ10/11, состояние каскада после каждого освобождения и действительность второго lease.
- Компоненты: создано/завершено `1/1`; возвращено 10 страниц; faults `0`; оставшихся device leases и ресурсов нет.
- EFI SHA-256: `3c6bafb362995c4a8a2af3881aaf1034ac941d277a81532587f71da7c7c6d902`.
- Образ SHA-256: `7717978db5489bb22cee1e340005f7b69832ea66733c482046b38b9dbf68d7fc`.
- Машинный отчёт: `TEMP/stage500-safe04-irq-cascade/platform-report.json`; журнал QEMU: `TEMP/stage500-safe04-irq-cascade/boot.log`.

## Границы результата

Это проверка двух одновременных IRQ lease на одном CPU. Она не закрывает SAFE-04 целиком и не подтверждает SMP, полную регрессию K8 или физическое оборудование.

## Файлы

- Созданы: `src/drivers/platform_irq_cascade_idle.gsl` — 5 строк; `docs/stages/KERNEL_STAGE_500.md` — 30 строк; `docs/reports/control-center/SAFE-04-IRQ-CASCADE-500.md` — 5 строк.
- Изменены: `src/kernel/core/platform_acceptance.gsl` — 1699 строк; `tools/host/build_impl.py` — 553 строки; `tools/host/platform_check.py` — 3627 строк; `CHANGELOG.md` — 3239 строк; `docs/roadmap/KERNEL_ROADMAP.md` — 336 строк; `docs/roadmap/KERNEL_CHECKLIST.md` — 760 строк.
