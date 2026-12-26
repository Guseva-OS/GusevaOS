# Этап 589 — SAFE-05: timeout wait-any очищает waiter для повторного вызова

**Дата:** 22 ноября 2026 года  
**Статус:** PASS в CPL3/QEMU профиле `ожидание-многих`; SAFE-05 остаётся открытым.

## Цель и результат

Проверить ненулевой timeout syscall 54 при валидном списке из четырёх IRQ-источников, когда ни один источник не готов. CPL3 вызывает wait-any с `timeout=2`; ожидаемый результат — `IPC_TIMEOUT`. Затем тот же компонент немедленно повторяет вызов с `timeout=0`; ожидаемый результат — `IPC_EMPTY`.

Второй вызов подтверждает, что timeout очистил waiter и не оставил компонент в `IPC_FULL` или со stale-состоянием. Гостевой marker `SAFE05_WANY_TIMEOUT_RETRY_PASS` требуется host-приёмкой; структурированный результат записывается в `platform-report.json`.

## Приёмка

- `py -X utf8 tools/host/build.py --out TEMP/stage589-safe05-wait-any-timeout-retry --platform-case ожидание-многих` — PASS.
- `py -X utf8 tests/kernel/test_boot.py --build TEMP/stage589-safe05-wait-any-timeout-retry --timeout 50` — PASS, QEMU 11.1.0/q35/TCG/128 МиБ/1 CPU.
- CPL3 wait-any с четырьмя источниками и timeout=2 вернул `IPC_TIMEOUT`; тот же список при timeout=0 сразу вернул `IPC_EMPTY`.
- В `platform-report.json` результат указан как PASS, `waiter_reusable=true`; маркер присутствует в `boot.log`.
- Регрессии этапов 583–588 прошли в том же запуске, включая cross-PTE, count/timeout и переполнение диапазона.
- Два компонента завершены; возвращена 51 страница; contained faults, capabilities, requests, device leases и object references — 0.
- Образ SHA-256: `54f887e37308f714c106b7b5659152935c57466435a1b5291ff400186b596e0b`.
- Artifact manifest содержит 96 записей; размеры и SHA-256 всех записей проверены.

## Границы

Проверен timeout wait-any на одном UP/QEMU-профиле и с невозбуждёнными IRQ-источниками. Это не закрывает SMP, конкурентное изменение PTE или полную K8-регрессию. Код ядра и ABI не менялись.

Предэтапный Office snapshot: `d986f689426095268f57dbac6a26988b7559d965` (`589 — SAFE-05 syscall54 тайм-аут wait-any и повтор`).

## Файлы этапа

| Файл | Назначение | Строки / изменение |
|---|---|---:|
| `src/drivers/platform_device.gsl` | CPL3-сценарий timeout/retry и marker | 1127 строк; +9 / −2 |
| `tools/host/platform_check.py` | Проверка marker и machine report | 4148 строк; +11 / −0 |
| `tests/kernel/test_boot.py` | Целевой загрузочный/QEMU runner, использован без изменений | Включён в снимок исходников |
| `docs/roadmap/KERNEL_CHECKLIST.md` | Текущая точка, SAFE-05 и индекс | 863 строки; +4 / −3 |
| `docs/roadmap/KERNEL_ROADMAP.md` | Сводка этапа | 1 строка |
| `CHANGELOG.md` | История этапов | 3798 строк; +7 / −0 |
| `docs/stages/KERNEL_STAGE_589.md` | Протокол этапа | создан; 44 строки |
| `docs/reports/control-center/SAFE-05-SYSCALL54-TIMEOUT-RETRY-589.md` | Отчёт карточки Control Center | создан; 33 строки |
| `TEMP/stage589-safe05-wait-any-timeout-retry/` | QEMU сборка и гостевые отчёты | 86 файлов; 35 962 327 байт |
| `TEMP/stage589-build.log`, `TEMP/stage589-qemu.log` | Журналы сборки и QEMU | создано; 202 и 663 строки |
| `TEMP/stage589-source-snapshot/` | Замороженные исходники и документы | создано; 8 файлов, перечислены в manifest |
| `TEMP/stage589-artifact-manifest.tsv` | Пути, размеры и SHA-256 | создан; 97 строк; все 96 записей проверены |
