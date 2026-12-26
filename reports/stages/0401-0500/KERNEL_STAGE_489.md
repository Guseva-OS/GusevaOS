# Этап 489 — SAFE-04: смежные Port leases и типы ресурсов

**Дата:** 21 ноября 2026 года  
**Статус:** целевой этап принят Codex; SAFE-04 остаётся в работе.

## Результат

В гостевой CPL3-приёмке добавлены две положительные проверки границ syscall 28:

- Одновременная выдача Port-диапазонов `[244,246)` и `[246,247)` проходит: смежные диапазоны не имеют общего порта.
- Одновременная выдача Port 8 и IRQ 8 проходит: одинаковое числовое значение не делает разные типы ресурсов конфликтующими.

Проверки используют assertions 320–327. Оба сценария освобождают полученные leases; итоговая приёмка подтверждает отсутствие остаточных device leases. Каталог mode 26 теперь содержит индексы 0–7, а проверки за границей переведены на 8 и 9. Ядро и syscall ABI не менялись; операции физического I/O на тестовых ресурсах не выполняются.

## Проверка

- Предэтапный Office Git backup: `a1a5ebe4f66c8270e476c80c99ef06fa30ed1548`, ветка `backup/stage-snapshots`, метка `489 — смежные Port leases и разделение типов устройств`.
- Сборка: `python -X utf8 tools/host/build.py --out TEMP/stage489-device-range-positive-boundaries --platform-case ожидание-многих` — PASS.
- QEMU: `python -X utf8 tests/kernel/test_boot.py --build TEMP/stage489-device-range-positive-boundaries --timeout 60` — PASS, QEMU 11.1/q35/TCG/128 МиБ/1 CPU.
- Два компонента завершены, 41 страница возвращена, faults и остаточные capabilities/IPC requests/device leases/object references — 0; IRQ events/acks — 1/1.
- Образ SHA-256 `fed65575887f924a8eb239715280247ba83323c827cc993fdeeb0242ae6e34f5`; EFI SHA-256 `726dc70b90fd8f5b1065ea6224f29bfe31df14c4c0122bca1f9f6ccb49e11526`.
- Артефакты и отчёты: `TEMP/stage489-device-range-positive-boundaries/`.

## Границы

Один целевой CPL3/QEMU-профиль на одном CPU. Полный SAFE-04, K8, SMP и физическое оборудование этим этапом не проверялись.

## Файлы и объём

Созданы: этот отчёт этапа — 31 строка; `docs/reports/control-center/SAFE-04-DEVICE-RANGE-POSITIVE-489.md` — 24 строки. Изменены `src/drivers/platform_device.gsl` (718 строк), `src/kernel/core/platform_acceptance.gsl` (1664), `CHANGELOG.md` (3171), `docs/roadmap/KERNEL_ROADMAP.md` (328) и `docs/roadmap/KERNEL_CHECKLIST.md` (755).

