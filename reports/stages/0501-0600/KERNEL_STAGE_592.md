# Этап 592 — SAFE-05: syscall 68 отклоняет старшие биты requested_rights

**Дата:** 22 ноября 2026 года  
**Статус:** PASS в CPL3/QEMU профиле `surface`; SAFE-05 остаётся открытым.

## Цель и результат

Проверить, что syscall 68 анализирует всё 64-битное поле `requested_rights`, а не только младшие биты. Гостевой CPL3 передал полный 40-байтовый GUP1-дескриптор по адресу `reserve+4064`; поле прав находится в последнем qword через границу двух PTE.

Значения `2^63` и `UINT64_MAX` оба дали `IPC_DENIED`. Предыдущая проверка значения `1` этапа 591 также прошла в той же свежей сборке. С нулевыми правами тот же повреждённый GUP1-дескриптор дошёл до проверки формата и вернул `IPC_BAD_MESSAGE`. Потомок при отказах не создан.

## Приёмка

- Сборка: `py -X utf8 tools/host/build.py --out TEMP/stage592-safe05-syscall68-high-rights --platform-case surface` — PASS.
- QEMU: `py -X utf8 tests/kernel/test_boot.py --build TEMP/stage592-safe05-syscall68-high-rights --timeout 180` — PASS, QEMU 11.1.0/q35/TCG/UEFI/128 МиБ/1 CPU.
- Cross-PTE descriptor, смещение 4064, поле прав смещение 32: `2^63` → `IPC_DENIED`; `UINT64_MAX` → `IPC_DENIED`; `1` — регрессия этапа 591 → `IPC_DENIED`.
- Нулевые права → `IPC_BAD_MESSAGE` на проверке повреждённого GUP1; компонент не создаётся при отказе.
- Один компонент, один spawn в контрольном профиле; возвращено 35 страниц; faults и остаточные capabilities/requests/device leases/object references — 0.
- Образ SHA-256: `43cf8438806c91a3c6d6059ec05956b41dfe79355a2ca53788b23336760621b`.
- Артефакты и снимок исходников перечислены в манифесте; SHA-256 каждого файла проверен.

## Границы

Это один CPL3/QEMU-профиль на одном CPU. Проверены три ненулевых значения: младший бит (`1`), старший бит (`2^63`) и все биты (`UINT64_MAX`). Это не доказывает SMP или конкурентную стабильность отображений и не закрывает полную K8-регрессию. Ядро и ABI не менялись.

Предэтапный Office snapshot: `406c4f8e2e128666bd023f2c0b56369b2efdcc8d` (`592 — SAFE-05 syscall 68: проверка старших битов requested_rights`).

## Файлы этапа

| Файл | Назначение | Строки / изменение |
|---|---|---:|
| `src/drivers/platform_surface.gsl` | CPL3 cross-PTE проверки прав `1`, `2^63`, `UINT64_MAX` | 841 строк; +9 / −0 |
| `tools/host/platform_check.py` | Oracle трёх отказов и machine report | 4196 строк; +24 / −4 |
| `tests/kernel/test_boot.py` | QEMU runner, без изменений | Использован без изменений |
| `docs/roadmap/KERNEL_CHECKLIST.md` | Текущая точка, SAFE-05 и индекс | +4 / −3; 575 отчётов |
| `docs/roadmap/KERNEL_ROADMAP.md` | Сводка этапа | +1 / −1 строка |
| `CHANGELOG.md` | История этапа | +7 строк |
| `docs/stages/KERNEL_STAGE_592.md` | Протокол этапа | создан; 43 строк |
| `docs/reports/control-center/SAFE-05-SYSCALL68-HIGH-RIGHTS-592.md` | Отчёт карточки Control Center | создан; 32 строк |
| `TEMP/stage592-safe05-syscall68-high-rights/` | QEMU сборка и гостевые артефакты | 75 файлов; 35 835 295 байт |
| `TEMP/stage592-build.log`, `TEMP/stage592-qemu.log` | Журналы сборки и QEMU | 202 и 995 строк |
| `TEMP/stage592-source-snapshot/` | Замороженные исходники и документы | 8 файлов, перечислены в manifest |
| `TEMP/stage592-artifact-manifest.tsv` | Пути, размеры и SHA-256 | 86 строк; 85 записей проверены |
