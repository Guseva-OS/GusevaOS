# Этап 588 — SAFE-05: переполнение максимального диапазона списка syscall 54

**Дата:** 22 ноября 2026 года  
**Статус:** PASS в CPL3/QEMU профиле `ожидание-многих`; SAFE-05 остаётся открытым.

## Цель и результат

Проверить верхнюю границу адресного диапазона для максимального списка wait-any. В CPL3 выполнен syscall 54 с `buffer=18446744073709551552` (`0xffffffffffffffc0`), `count=4`, `timeout=100`. Чтение 64 байт пересекло бы `UINT64_MAX`, поэтому ядро должно безопасно вернуть `IPC_BAD_POINTER`.

Гостевой компонент проверил точный код отказа и вывел marker `SAFE05_WANY_OVERFLOW_PASS`; host-приёмка требует marker и добавляет структурированный результат в `platform-report.json`. Переданный список не читается после обнаруженного переполнения диапазона.

## Приёмка

- `py -X utf8 tools/host/build.py --out TEMP/stage588-safe05-wait-any-range-overflow --platform-case ожидание-многих` — PASS.
- `py -X utf8 tests/kernel/test_boot.py --build TEMP/stage588-safe05-wait-any-range-overflow --timeout 50` — PASS, QEMU 11.1.0/q35/TCG/128 МиБ/1 CPU.
- `platform-report.json`: максимальный диапазон 64 байта, вычисленный конец после переполнения равен `0`, результат — `IPC_BAD_POINTER`.
- В том же запуске подтверждены count/timeout preflight, максимум count=4, неверная запись и обе PTE-hole регрессии.
- Два компонента завершены; возвращена 51 страница; contained faults, capabilities, requests, device leases и object references — 0.
- Образ SHA-256: `e2bab4865bffc6480d2a075f7d771cd9bc31f19069bbec3aa71a9e504b6e1882`.
- Artifact manifest содержит 96 записей; размеры и SHA-256 всех записей проверены.

## Границы

Это гостевая проверка одного UP/QEMU профиля и конкретного переполнения диапазона при максимальном count. Она не закрывает SMP, конкурентное изменение PTE или полную K8-регрессию. ABI и общая политика ядра не менялись.

Предэтапный Office snapshot: `6c6a64b44d905f7302806e4c4be8dd5a2f9989d5` (`588 — SAFE-05 syscall54 гостевой отказ буфера у верхней границы VA`).

## Файлы этапа

| Файл | Назначение | Строки / изменение |
|---|---|---:|
| `src/drivers/platform_device.gsl` | CPL3-сценарий максимального диапазона и marker | 1120 строк; +8 / −1 |
| `tools/host/platform_check.py` | Проверка marker и machine report | 4137 строк; +12 / −0 |
| `tests/kernel/test_boot.py` | Целевой загрузочный/QEMU runner, использован без изменений | Включён в снимок исходников |
| `docs/roadmap/KERNEL_CHECKLIST.md` | Текущая точка, SAFE-05 и индекс | 862 строки; +4 / −3 |
| `docs/roadmap/KERNEL_ROADMAP.md` | Сводка этапа | 1 строка |
| `CHANGELOG.md` | История этапов | 3791 строка; +7 / −0 |
| `docs/stages/KERNEL_STAGE_588.md` | Протокол этапа | создан; 43 строки |
| `docs/reports/control-center/SAFE-05-SYSCALL54-RANGE-OVERFLOW-588.md` | Отчёт карточки Control Center | создан; 32 строки |
| `TEMP/stage588-safe05-wait-any-range-overflow/` | QEMU сборка и гостевые отчёты | 86 файлов; 35 958 608 байт |
| `TEMP/stage588-build.log`, `TEMP/stage588-qemu.log` | Журналы сборки и QEMU | создано; 202 и 654 строки |
| `TEMP/stage588-source-snapshot/` | Замороженные исходники и документы | создано; 8 файлов, перечислены в manifest |
| `TEMP/stage588-artifact-manifest.tsv` | Пути, размеры и SHA-256 | создан; 97 строк; все 96 записей проверены |
