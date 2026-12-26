# Этап 593 — SAFE-05: все однобитные requested_rights отклоняются syscall 68

**Дата:** 22 ноября 2026 года  
**Статус:** PASS в CPL3/QEMU профиле `surface`; SAFE-05 остаётся открытым.

## Цель и результат

Проверить всё 64-битное поле `requested_rights` не только по крайним значениям. CPL3 64 раза вызвал syscall 68 с полным 40-байтовым GUP1-дескриптором на `reserve+4064`; поле права находилось за границей двух PTE. В каждом вызове устанавливался ровно один бит — от бита 0 до бита 63.

Все 64 значения получили `IPC_DENIED`. В гостевом действии каждый результат проверяется отдельно до перехода к следующей маске; host acceptance также подтверждает счётчик 64, последнюю маску `2^63` и последний код отказа. С нулевым полем тот же повреждённый GUP1 дошёл до проверки формата и вернул `IPC_BAD_MESSAGE`.

## Приёмка

- Сборка: `py -X utf8 tools/host/build.py --out TEMP/stage593-safe05-syscall68-rights-matrix --platform-case surface` — PASS.
- QEMU: `py -X utf8 tests/kernel/test_boot.py --build TEMP/stage593-safe05-syscall68-rights-matrix --timeout 180` — PASS, QEMU 11.1.0/q35/TCG/UEFI/128 МиБ/1 CPU.
- Полный CPL3 descriptor 40 байт, адрес `reserve+4064`, поле прав offset 32: 64/64 однобитных масок от `1` до `2^63` получили `IPC_DENIED`.
- Предыдущие значения `UINT64_MAX` и `1` проверены этапами 592 и 591 в том же целевом профиле; ноль приводит к `IPC_BAD_MESSAGE` на повреждённом пакете.
- Новый потомок при отказах не создан; один рабочий компонент, возвращено 35 страниц, faults и остаточные capabilities/requests/device leases/object references — 0.
- Образ SHA-256: `c77f6ece3f6a3a35cb2b23355776e89259925cbe1137791ec52bafb1dd6fef75`.
- Манифест фиксирует сборку, журналы и снимок исходников; SHA-256 всех записей проверен.

## Границы

Профиль CPL3/QEMU работает на одном CPU. Этот тест проверяет каждое одиночное установленное битовое значение поля, но не SMP, конкурентное изменение PTE или полную K8-регрессию. Ядро и ABI не менялись.

Предэтапный Office snapshot: `6cd100cfd881df98010abaef2cf65d9f5e5dc643` (`593 — SAFE-05 syscall 68: полный набор однобитных requested_rights`).

## Файлы этапа

| Файл | Назначение | Строки / изменение |
|---|---|---:|
| `src/drivers/platform_surface.gsl` | Гостевой цикл по 64 однобитным маскам | 856 строк; +15 / −0 |
| `tools/host/platform_check.py` | Проверка счётчика и результат матрицы | 4215 строк; +24 / −5 |
| `tests/kernel/test_boot.py` | QEMU runner, без изменений | Использован без изменений |
| `docs/roadmap/KERNEL_CHECKLIST.md` | Текущая точка, SAFE-05 и индекс | +4 / −3; 576 отчётов |
| `docs/roadmap/KERNEL_ROADMAP.md` | Сводка этапа | +1 / −1 строка |
| `CHANGELOG.md` | История этапа | +6 строк |
| `docs/stages/KERNEL_STAGE_593.md` | Полный протокол | создан; 43 строки |
| `docs/reports/control-center/SAFE-05-SYSCALL68-RIGHTS-MATRIX-593.md` | Отчёт карточки Control Center | создан; 32 строки |
| `TEMP/stage593-safe05-syscall68-rights-matrix/` | QEMU сборка и гостевые артефакты | 75 файлов; 35 838 207 байт |
| `TEMP/stage593-build.log`, `TEMP/stage593-qemu.log` | Журналы сборки и QEMU | 202 и 1015 строк |
| `TEMP/stage593-source-snapshot/` | Замороженные исходники и документы | 8 файлов, перечислены в manifest |
| `TEMP/stage593-artifact-manifest.tsv` | Пути, размеры и SHA-256 | 86 строк; 85 записей проверены |
