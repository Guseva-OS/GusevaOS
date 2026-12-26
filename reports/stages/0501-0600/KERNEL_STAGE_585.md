# Этап 585 — SAFE-05: malformed запись syscall 54 через PTE

**Дата:** 22 ноября 2026 года  
**Статус:** PASS в целевом профиле QEMU `ожидание-многих`; SAFE-05 остаётся открытым.

## Цель

Проверить в гостевом CPL3-сценарии, что syscall 54 полностью копирует cross-PTE список, но отвергает неверный тип записи во втором элементе, расположенном на странице 265. После ошибки корректный повтор должен работать.

## Изменения

- Во втором элементе 32-байтового wait-any списка временно установлен неизвестный тип `4`.
- Ожидаемое поведение: syscall 54 возвращает `IPC_BAD_MESSAGE`; после восстановления типа `3` тот же вызов возвращает `IPC_EMPTY`.
- Host report дополнен отдельным машинным результатом для malformed второй записи.
- Ядро и ABI не менялись.

## Приёмка

- `py -X utf8 -m py_compile tools/host/platform_check.py` — PASS.
- `py -X utf8 tools/host/build.py --out TEMP/stage585-safe05-wait-any-invalid-second --platform-case ожидание-многих` — PASS.
- `py -X utf8 tests/kernel/test_boot.py --build TEMP/stage585-safe05-wait-any-invalid-second --timeout 50` — PASS, QEMU 11.1.0/q35/TCG/128 МиБ/1 CPU.
- Гостевой результат: запись второго элемента по адресу `34360823808` → `IPC_BAD_MESSAGE`; исправленный повтор → `IPC_EMPTY`.
- Регрессии первой и второй PTE-hole из этапов 583–584 также прошли в том же QEMU запуске.
- Два компонента завершены; возвращена 51 страница; faults=0; остаточные capabilities, requests, device leases и object references=0. Образ SHA-256: `04a6f21c85fd1320e8700b0ed614b6f7550a1a18f39ba808a82607265f560617`.

## Границы

Один UP/QEMU профиль; SMP, конкурентное изменение PTE и полная K8-регрессия не проверены. SAFE-05 остаётся открытым.

Предэтапный Office Git snapshot: `39f9656d619fc492d15368cbc9fe3fc641b5ca67` (`585 — SAFE-05 syscall54 accepted range under first/second PTE holes`). SHA-256 и размеры 86 файлов сборки, двух журналов и восьми замороженных копий исходников/документов проверены по `TEMP/stage585-artifact-manifest.tsv` (97 строк с заголовком).

## Файлы этапа

| Файл | Назначение | Строки / изменение |
|---|---|---:|
| `src/drivers/platform_device.gsl` | CPL3 malformed second-record и retry | 1 085 строк; +4 / −1 |
| `tools/host/platform_check.py` | Машинная запись гостевого результата | 4 102 строки; +7 / −0 |
| `docs/roadmap/KERNEL_CHECKLIST.md` | Текущая точка и индекс | 859 строк; +3 / −2 |
| `docs/roadmap/KERNEL_ROADMAP.md` | Сводка этапа | 1 строка; +1 / −1 |
| `CHANGELOG.md` | Хронология результата | 3 771 строка; +6 / −0 |
| `docs/stages/KERNEL_STAGE_585.md` | Протокол этапа | создан; 45 строк |
| `docs/reports/control-center/SAFE-05-SYSCALL54-MALFORMED-SECOND-CROSS-PTE-585.md` | Отчёт карточки Control Center | создан; 31 строка |
| `TEMP/stage585-safe05-wait-any-invalid-second/` | QEMU сборка и гостевые отчёты | 86 файлов; 35 945 577 байт |
| `TEMP/stage585-source-snapshot/` | Замороженные копии исходников и документов результата этапа | 8 файлов; см. manifest |
| `TEMP/stage585-artifact-manifest.tsv` | Размеры и SHA-256 сборки, журналов и замороженных файлов | 97 строк; проверен |
