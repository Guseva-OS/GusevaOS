# Этап 482 — SAFE-04: граница каталога ресурсов syscall 28

**Статус: целевая CPL3/QEMU-приёмка PASS.** Проверены индексы на границе каталога и сразу за ней; SAFE-04 остаётся открытым.

## Изменение

В профиле `ожидание-многих` зарегистрировано пять ресурсов с индексами 0–4. CPL3-компонент с полномочием управления устройствами вызывает syscall 28 с индексами 5 (точно за концом каталога) и 6. Оба вызова должны вернуть `IPC_DENIED`; результаты проверяются драйвером и входят в его код завершения.

Добавлены две проверки в `src/drivers/platform_device.gsl`. Код ядра и ABI не менялись.

## Проверка

- Предэтапный Office Git backup: `3d8421d60ce3b52fc1bd80fc6215b8cea2de2d24`, ветка `backup/stage-snapshots`.
- Сборка: `python -X utf8 tools/host/build.py --out TEMP/stage482-resource-index-fencepost --platform-case ожидание-многих` — PASS.
- QEMU: `python -X utf8 tests/kernel/test_boot.py --build TEMP/stage482-resource-index-fencepost --timeout 60` — PASS.
- QEMU 11.1.0, q35/TCG, 128 МиБ, 1 CPU. SHA-256 образа: `bc275f9ede334b801e50c28eb6829eb966c15645e5f2641d81f412f8c5f0d3c1`.
- Оба компонента завершились со статусом 3 и кодом 0; CPL3 assertion failures и faults — 0.
- Возвращено 40 страниц; остаточные полномочия, IPC-запросы, device leases и ссылки на объекты — 0.
- Артефакты: `TEMP/stage482-resource-index-fencepost/`.

## Ограничения

PASS подтверждает индексы 5 и 6 для каталога из пяти записей в одном профиле и на одном CPU. Он не является полным аудитом syscall 28, SAFE-04, K8 или SMP.

## Файлы этапа

- `src/drivers/platform_device.gsl`: 7 добавленных строк, удалений нет.
- Созданы номерной отчёт и отчёт Центра разработки.
- Обновлены `CHANGELOG.md`, `docs/roadmap/KERNEL_ROADMAP.md`, `docs/roadmap/KERNEL_CHECKLIST.md`.
