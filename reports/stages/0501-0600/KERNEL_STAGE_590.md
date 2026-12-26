# Этап 590 — SAFE-05: истечение максимального допустимого timeout syscall 54

**Дата:** 22 ноября 2026 года  
**Статус:** PASS в CPL3/QEMU профиле `ожидание-многих`; SAFE-05 остаётся открытым.

## Цель и результат

Проверить верхнюю допустимую границу timeout не только на входной валидации, но и в реальном ожидании. CPL3 вызывает syscall 54 с валидным списком четырёх невозбуждённых IRQ-источников и `timeout=100` — максимальным разрешённым значением. Ожидаемый результат — `IPC_TIMEOUT` после ожидания.

После timeout тот же компонент немедленно выполняет poll с `timeout=0`; он получает `IPC_EMPTY`, что подтверждает очистку waiter и повторное использование слота. Host-приёмка требует marker `SAFE05_WANY_MAX_TIMEOUT_PASS` и записывает оба результата в `platform-report.json`.

## Приёмка

- `py -X utf8 tools/host/build.py --out TEMP/stage590-safe05-wait-any-max-timeout --platform-case ожидание-многих` — PASS.
- `py -X utf8 tests/kernel/test_boot.py --build TEMP/stage590-safe05-wait-any-max-timeout --timeout 50` — PASS, QEMU 11.1.0/q35/TCG/128 МиБ/1 CPU.
- CPL3 wait-any с count=4 и timeout=100 вернул `IPC_TIMEOUT`; немедленный poll того же списка вернул `IPC_EMPTY`.
- Marker присутствует в `boot.log`; `platform-report.json` фиксирует `waiter_reusable=true`.
- Повторно прошли сценарии timeout=2, переполнения диапазона, count/timeout preflight, cross-PTE, malformed записи и PTE-hole.
- Два компонента завершены; возвращена 51 страница; contained faults, capabilities, requests, device leases и object references — 0.
- Образ SHA-256: `bfb498258c9e0b770ddc91076661a13a267d1872c38476ed942805657fd510a1`.
- Artifact manifest содержит 96 записей; размеры и SHA-256 всех записей проверены.

## Границы

Проверено фактическое истечение максимального timeout в одном UP/QEMU-профиле без готовых IRQ-событий. Это не закрывает SMP, конкурентное изменение PTE или полную K8-регрессию. Код ядра и ABI не менялись.

Предэтапный Office snapshot: `7b6cf1f9863982ef80208c7b1df60fe06a260256` (`590 — SAFE-05 syscall54 максимальный timeout и повтор`).

## Файлы этапа

| Файл | Назначение | Строки / изменение |
|---|---|---:|
| `src/drivers/platform_device.gsl` | CPL3-сценарий максимального timeout/retry и marker | 1134 строки; +8 / −1 |
| `tools/host/platform_check.py` | Проверка marker и machine report | 4159 строк; +11 / −0 |
| `tests/kernel/test_boot.py` | Целевой загрузочный/QEMU runner, использован без изменений | Включён в снимок исходников |
| `docs/roadmap/KERNEL_CHECKLIST.md` | Текущая точка, SAFE-05 и индекс | 864 строки; +4 / −3 |
| `docs/roadmap/KERNEL_ROADMAP.md` | Сводка этапа | 1 строка |
| `CHANGELOG.md` | История этапов | 3805 строк; +7 / −0 |
| `docs/stages/KERNEL_STAGE_590.md` | Протокол этапа | создан; 44 строки |
| `docs/reports/control-center/SAFE-05-SYSCALL54-MAX-TIMEOUT-590.md` | Отчёт карточки Control Center | создан; 32 строки |
| `TEMP/stage590-safe05-wait-any-max-timeout/` | QEMU сборка и гостевые отчёты | 86 файлов; 35 966 016 байт |
| `TEMP/stage590-build.log`, `TEMP/stage590-qemu.log` | Журналы сборки и QEMU | создано; 202 и 672 строки |
| `TEMP/stage590-source-snapshot/` | Замороженные исходники и документы | создано; 8 файлов, перечислены в manifest |
| `TEMP/stage590-artifact-manifest.tsv` | Пути, размеры и SHA-256 | создан; 97 строк; все 96 записей проверены |
