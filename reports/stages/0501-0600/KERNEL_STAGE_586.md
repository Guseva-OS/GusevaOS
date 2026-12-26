# Этап 586 — SAFE-05: максимальный wait-any список через две PTE

**Дата:** 22 ноября 2026 года  
**Статус:** PASS в целевом CPL3/QEMU профиле `ожидание-многих`; SAFE-05 остаётся открытым.

## Цель и результат

Проверить предельный список syscall 54 из четырёх источников: 64 байта начинаются за 16 байт до границы и пересекают динамические PTE 264–265. После трёх корректных элементов четвёртый с типом `4` должен дать `IPC_BAD_MESSAGE`; после исправления типа повтор должен завершиться `IPC_EMPTY` либо вернуть допустимый индекс готового источника 1–4.

Первый запуск обнаружил ошибку самой тестовой фикстуры: после снятия и повторного отображения второй PTE новые элементы были обнулены и не восстановлены. Фикстура исправлена и повторная гостевая приёмка прошла. Код ядра и ABI не менялись.

## Приёмка

- `py -X utf8 tools/host/build.py --out TEMP/stage586-safe05-wait-any-max-count-r6 --platform-case ожидание-многих` — PASS.
- `py -X utf8 tests/kernel/test_boot.py --build TEMP/stage586-safe05-wait-any-max-count-r6 --timeout 50` — PASS, QEMU 11.1.0/q35/TCG/128 МиБ/1 CPU.
- Гостевой host report подтвердил count=4, length=64, неверный последний элемент → `IPC_BAD_MESSAGE`, допустимый повтор → `IPC_EMPTY` или индекс готового источника 1–4.
- Первая и вторая PTE-hole в 64-байтовом диапазоне вернули `IPC_BAD_POINTER`; регрессия malformed второго элемента этапа 585 также прошла.
- Два компонента завершены; возвращена 51 страница; faults=0; остаточные capabilities, requests, device leases и object references=0.
- Образ SHA-256: `cbc3c0e4512876a4f112ba162359c60147ba99cba1c889390d31d415cd2f1d66`.
- Артефакты и замороженные исходники перечислены в `TEMP/stage586-artifact-manifest.tsv`; 97 строк с заголовком, все размеры и SHA-256 проверены.

## Границы

Это проверка максимального wait-any списка в одном UP/QEMU профиле. Она не закрывает SMP, конкурентное изменение PTE или полную K8-регрессию; SAFE-05 остаётся открытым.

Предэтапный Office snapshot: `d045bd9925df27c2a549147bc1d23995ad9231d7` (`586 — SAFE-05 syscall54 malformed cross-PTE wait-any continuation (final checklist sync)`).

## Файлы этапа

| Файл | Назначение | Строки / изменение |
|---|---|---:|
| `src/drivers/platform_device.gsl` | CPL3-фикстура: четыре записи, отказ четвёртой и повтор | 1 104 строки; +24 / −5 |
| `tools/host/platform_check.py` | Проверка маркера и машинный отчёт | 4 114 строк; +14 / −2 |
| `docs/roadmap/KERNEL_CHECKLIST.md` | Текущий статус SAFE-05 и индекс этапов | 860 строк; +4 / −3 |
| `docs/roadmap/KERNEL_ROADMAP.md` | Текущая сводка | 1 строка; +1 / −1 |
| `CHANGELOG.md` | Хронология 583–586 в обратном порядке | 3 778 строк; +25 / −18 |
| `docs/stages/KERNEL_STAGE_586.md` | Протокол этапа | создан; 42 строки |
| `docs/reports/control-center/SAFE-05-SYSCALL54-MAX-COUNT-CROSS-PTE-586.md` | Отчёт карточки Control Center | создан; 28 строк |
| `TEMP/stage586-safe05-wait-any-max-count-r6/` | QEMU сборка и гостевые отчёты | 86 файлов; 35 951 797 байт |
| `TEMP/stage586-source-snapshot/` | Замороженные исходники и документы | 8 файлов; см. manifest |
| `TEMP/stage586-artifact-manifest.tsv` | Пути, размеры и SHA-256 | 97 строк; проверен |

