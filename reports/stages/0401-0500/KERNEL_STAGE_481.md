# Этап 481 — SAFE-04: переполненный индекс ресурса syscall 28

**Статус: целевая CPL3/QEMU-приёмка PASS.** Проверен отказ для индекса ресурса `U64_MAX`; SAFE-04 остаётся открытым.

## Изменение

Компонент с полномочием управления устройствами вызывает syscall 28 для существующей цели, передавая `U64_MAX` как индекс ресурса. Ожидается `IPC_DENIED`: индекс должен быть отклонён до расчёта адреса записи в каталоге устройств и до выделения lease. Несовпадение блокирует код успешного завершения CPL3-компонента.

Изменён только `src/drivers/platform_device.gsl`: добавлены вызов и assertion. Код ядра и ABI не менялись.

## Проверка

- Предэтапный Office Git backup: `49c424cb3e85681e3a0c6a06ae52ef1b37898673`, ветка `backup/stage-snapshots`.
- Сборка: `python -X utf8 tools/host/build.py --out TEMP/stage481-resource-index-overflow --platform-case ожидание-многих` — PASS.
- QEMU: `python -X utf8 tests/kernel/test_boot.py --build TEMP/stage481-resource-index-overflow --timeout 60` — PASS.
- QEMU 11.1.0, q35/TCG, 128 МиБ, 1 CPU. SHA-256 образа: `ae6548b723e3111e66171c97a00c0ff26885fa884dc21dd93759f99efde3662`.
- CPL3 assertion failures и faults — 0; оба компонента завершились со статусом 3 и кодом 0.
- Host-приёмка: возвращено 40 страниц; остаточные полномочия, IPC-запросы, device leases и ссылки на объекты — 0.
- Артефакты: `TEMP/stage481-resource-index-overflow/`.

## Ограничения

PASS подтверждает один недопустимый индекс в целевом профиле на одном CPU. Он не закрывает все границы syscall 28, SAFE-04, полную K8-регрессию или SMP.

## Файлы этапа

- `src/drivers/platform_device.gsl`: 4 добавленные строки, удалений нет.
- Созданы этот номерной отчёт и отчёт Центра разработки.
- Обновлены `CHANGELOG.md`, `docs/roadmap/KERNEL_ROADMAP.md`, `docs/roadmap/KERNEL_CHECKLIST.md`.
