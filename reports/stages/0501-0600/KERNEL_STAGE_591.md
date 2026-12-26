# Этап 591 — SAFE-05: syscall 68 запрещает приложению назначать права потомку

**Дата:** 22 ноября 2026 года  
**Статус:** PASS в CPL3/QEMU профиле `surface`; SAFE-05 остаётся открытым.

## Цель и результат

Проверить в гостевой системе, что syscall 68 не принимает запрошенные приложением права для запускаемого компонента. CPL3 передаёт полный 40-байтовый GUP1-дескриптор, расположенный на `reserve+4064` и пересекающий две PTE. В поле `requested_rights` (смещение 32) записано `1`.

Ядро возвращает `IPC_DENIED`. Затем тот же дескриптор с `requested_rights=0` доходит до проверки заведомо повреждённого GUP1 и возвращает `IPC_BAD_MESSAGE`. Это подтверждает, что отказ вызван именно попыткой назначить права; дочерний компонент на отказе не создаётся.

## Приёмка

- `py -X utf8 tools/host/build.py --out TEMP/stage591-safe05-syscall68-rights-denial --platform-case surface` — PASS.
- `py -X utf8 tests/kernel/test_boot.py --build TEMP/stage591-safe05-syscall68-rights-denial --timeout 180` — PASS, QEMU 11.1.0/q35/TCG/UEFI/128 МиБ/1 CPU.
- Cross-PTE descriptor, `requested_rights=1` → `IPC_DENIED`; после сброса прав в 0 тот же дескриптор дошёл до GUP1-валидации → `IPC_BAD_MESSAGE`.
- `platform-report.json` записал `new_component_created_on_denial=false`; прежний PTE-hole/prefix-preservation сценарий этапа 540 также прошёл.
- Один компонент, один ожидаемый spawn; возвращено 35 страниц; faults, capabilities, requests, device leases и object references — 0.
- Образ SHA-256: `eae98f6b68b116a1a4cd75e9c95b0017f130da25ffe62122ca4e38b9fd7732f9`.
- Artifact manifest содержит 85 записей; размеры и SHA-256 всех записей проверены.

## Границы

Проверена политика requested rights для динамического cross-PTE descriptor в одном UP/QEMU-профиле. Это не закрывает SMP, конкурентное изменение PTE или полную K8-регрессию. Код ядра и ABI не менялись.

Предэтапный Office snapshot: `b9b9deca743080136b0a4cb4d92575f5d5ce0590` (`591 — SAFE-05 syscall68 гостевой запрет назначения полномочий`).

## Файлы этапа

| Файл | Назначение | Строки / изменение |
|---|---|---:|
| `src/drivers/platform_surface.gsl` | CPL3 cross-PTE descriptor с ненулевыми requested rights | 832 строки; +12 / −0 |
| `tools/host/platform_check.py` | Гостевая проверка IPC_DENIED и machine report | 4176 строк; +21 / −4 |
| `tests/kernel/test_boot.py` | Целевой загрузочный/QEMU runner, использован без изменений | Включён в снимок исходников |
| `docs/roadmap/KERNEL_CHECKLIST.md` | Текущая точка, SAFE-05 и индекс | +4 / −3 строки; 574 отчёта |
| `docs/roadmap/KERNEL_ROADMAP.md` | Сводка этапа | 1 строка |
| `CHANGELOG.md` | История этапов | +6 строк |
| `docs/stages/KERNEL_STAGE_591.md` | Протокол этапа | создан; 43 строки |
| `docs/reports/control-center/SAFE-05-SYSCALL68-REQUESTED-RIGHTS-591.md` | Отчёт карточки Control Center | создан; 33 строки |
| `TEMP/stage591-safe05-syscall68-rights-denial/` | QEMU сборка и гостевые отчёты | 75 файлов; 35 832 143 байта |
| `TEMP/stage591-build.log`, `TEMP/stage591-qemu.log` | Журналы сборки и QEMU | создано; 202 и 972 строки |
| `TEMP/stage591-source-snapshot/` | Замороженные исходники и документы | создано; 8 файлов, перечислены в manifest |
| `TEMP/stage591-artifact-manifest.tsv` | Пути, размеры и SHA-256 | создан; 86 строк; все 85 записей проверены |
