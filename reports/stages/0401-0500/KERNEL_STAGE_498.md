# Этап 498 — SAFE-04: маскирование IRQ при аварийном завершении владельца

**Дата:** 21 ноября 2026 года  
**Статус:** целевой этап принят Codex; SAFE-04 остаётся в работе.

## Результат

Обнаружен разрыв в очистке IRQ lease. Явный syscall 29 маскировал линию перед уничтожением lease, но `p_end` при аварийном завершении компонента вызывал `p_device_destroy` напрямую. В результате владелец мог упасть с активным IRQ lease, оставив линию PIC размаскированной.

Маскирование перенесено в общий `p_device_destroy`. Теперь оно выполняется для IRQ lease при явном освобождении и при очистке ресурсов завершившегося владельца. Дублирующий вызов `p_pic_mask` удалён из обработчика syscall 29. Устройство и его lease очищаются одним общим путём.

## Проверка

- Предэтапный Office Git backup: `9d1577bd0dfe9ed750f264f703f907a6cc5f0990`, ветка `office/backup/stage-snapshots`.
- Сборка: `python -X utf8 tools/host/build.py --out TEMP/stage498-irq-owner-exit-cleanup --platform-case irq --platform-count 1` — PASS.
- QEMU: `python -X utf8 tests/kernel/test_boot.py --build TEMP/stage498-irq-owner-exit-cleanup --timeout 60` — PASS; QEMU 11.1, q35/TCG, 128 МиБ, 1 CPU, UEFI.
- Регрессия syscall 29 и повторной выдачи: сборка `TEMP/stage498-irq-explicit-release-regression` с `--platform-case "ожидание-многих"` и QEMU — PASS. Два компонента, 41 возвращённая страница, faults и остаточные полномочия/запросы/device leases/object references — 0; `irq_stale_release_after_regrant=true`, `irq_stale_arm_after_regrant=true`.
- CPL3-владелец `65537` завершился ожидаемым page fault: вектор 14, error code 5, адрес 4096. После fault журнал содержит обязательное `IRQ: owner lease cleanup masked`.
- Завершён 1 компонент, запущен 1, возвращено 18 страниц; ожидаемый fault — 1. IRQ events/ACK — 1/0. Остаточных capabilities, запросов, device leases и object references — 0.
- QEMU завершил профиль с `PLATFORM: common execution IPC resources devices verified`; финальный PIC полностью замаскирован, IRQ в обслуживании нет.
- EFI SHA-256: `3c93f04fddd0c40b8d60adf92419c723ca0969d4076e833858a517e0c5b08068`; образ SHA-256: `60aa2a55d85d81921c91ac0926256b938452f8a476e932b068c7cd176eb9a711`.
- Регрессионные SHA-256: EFI `f02a9af654e617624c863984fb7de11722b9ab7aaa179b3f2c9fb361e7f7caca`; образ `27692d9a82223f13284eddfa6722d6efaa84ba859e69031c1db75f7e2165999b`.
- Артефакты: `TEMP/stage498-irq-owner-exit-cleanup/` (`boot.log` — 146 строк, `platform-report.json` — 26 строк) и `TEMP/stage498-irq-explicit-release-regression/` (`boot.log` — 162 строки).

## Границы результата

Проверен один адресный профиль аварийного завершения на одном CPU с QEMU/PIC. Это не проверка SMP, физического IRQ-устройства, нескольких одновременно активных линий или полного SAFE-04/K8. ABI не менялся. SAFE-04 остаётся открытым.

## Файлы

- Созданы: этот отчёт — 32 строки; `docs/reports/control-center/SAFE-04-IRQ-OWNER-FAULT-CLEANUP-498.md` — 22 строки.
- Изменены относительно предэтапного backup: `src/kernel/core/platform_core.gsl`, `src/kernel/core/platform_runtime.gsl`, `src/kernel/core/platform_acceptance.gsl`, `tools/host/platform_check.py`, `CHANGELOG.md`, `docs/roadmap/KERNEL_ROADMAP.md`, `docs/roadmap/KERNEL_CHECKLIST.md`.
