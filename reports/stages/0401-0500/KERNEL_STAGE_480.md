# Этап 480 — SAFE-04: повторное использование слота MMIO

**Статус: целевая CPL3/QEMU-приёмка PASS.** Проверены новое поколение MMIO handle после освобождения и отказ старому поколению; SAFE-04 остаётся открытым.

## Изменение

После освобождения MMIO lease компонент повторно запрашивает ресурс 2 для себя. Новый handle должен отличаться от освобождённого. С новым handle выполняется запись/чтение контрольного значения и восстановление исходного регистра. Старый handle после повторного выделения должен получать `IPC_DENIED` на syscall 23/24.

Результаты включены в CPL3 `device_check`, а значит, несовпадение блокирует успешный код завершения. Диагностические значения размещены в свободной области данных компонента, не пересекающей поля приёмки Port I/O. Изменён только `src/drivers/platform_device.gsl`; ядро и ABI не менялись.

## Проверка

- Предэтапный Office Git backup: `92d0f96429b4abd5fc2a6f9ae535fbfbb1743608`, ветка `backup/stage-snapshots`.
- Сборка: `python -X utf8 tools/host/build.py --out TEMP/stage480-mmio-generation-reuse --platform-case ожидание-многих` — PASS.
- QEMU: `python -X utf8 tests/kernel/test_boot.py --build TEMP/stage480-mmio-generation-reuse --timeout 60` — PASS.
- QEMU 11.1.0, q35/TCG, 128 МиБ, 1 CPU. SHA-256 образа: `7175764d19259604ad626af5720f6e2085bd23b8ea2cb399b8b97f18a0cb6ea2`.
- `platform-state.bin`: оба компонента завершились со статусом 3, кодом 0 и нулевым счётчиком CPL3 assertion failures.
- `platform-report.json`: возвращено 40 страниц; faults, полномочия, IPC-запросы, device leases и ссылки на объекты — 0.
- Первый прогон обнаружил пересечение диагностических offsets с существующими полями Port I/O; значения перенесены в свободную область, финальная сборка и QEMU-приёмка повторены.
- Артефакты: `TEMP/stage480-mmio-generation-reuse/`.

## Границы

PASS относится к этому сценарию одного CPL3/QEMU-профиля на одном CPU. Он не доказывает SMP-безопасность, полную K8-регрессию или завершение SAFE-04.

## Файлы этапа

- `src/drivers/platform_device.gsl`: 24 добавленные и 2 удалённые строки относительно предэтапного снимка.
- Созданы этот отчёт и `docs/reports/control-center/SAFE-04-MMIO-GENERATION-REUSE-480.md`.
- Обновлены `CHANGELOG.md`, `docs/roadmap/KERNEL_ROADMAP.md`, `docs/roadmap/KERNEL_CHECKLIST.md`.
