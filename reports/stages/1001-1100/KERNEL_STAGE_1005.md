# Этап 1005 — FS-01: сквозной OPEN(path) → READ

**Дата:** 2026-12-10  
**Статус:** PASS, ограниченный профиль UP/QEMU.  
**Связь:** SAFE-09 / карточка `SAFE-09-FS01-950`.  
**Предэтапный Office Git snapshot:** `9489e689b42d0babc2b17310f70a42502e7d4dc6`.

## Результат

CPL3-клиент передал имя `HELLO.TXT` через выданную ему разделяемую страницу и запрос IPC `OPEN`. FS-01 присоединила страницу по grant, скопировала имя в свою память и отключила grant; затем служба проверила имя, нашла запись в корневом каталоге FAT32, прочитала нужные метаданные и данные файла через независимую CPL3 BLK-службу и ATA-драйвер. Клиент получил успешный `OPEN`, выполнил `READ` и завершил запрос. Содержимое файла проверено службой.

Исправлена ошибочная приёмка по фиксированному индексу процесса: в этом профиле slot 0 — файловый клиент, slot 1 — BLK-служба, slot 2 — ATA-драйвер, slot 3 — FS-01. После выхода процессов проверка использует адреса диагностических буферов, сохранённые при настройке маршрута, а не пытается повторно разрешать уже завершённые ID.

## Подтверждение

- Сборка: `build_status=success`; образ SHA-256 `1ea1025c0ec8355a444be96c217dd6cfdf3068429a7184c534e5928d8276411c`.
- QEMU 11.1, q35/TCG, 1 CPU, 128 MiB: `result=PASS`, `cpu_halted=true`, штатный `KERNEL: halt`.
- 4 CPL3-компонента, 4 запуска, 151 освобождённая страница, `faults=0`.
- Гостевые маркеры: `FAT32_READ_PASS`, `FS01_OPEN_PATH_READ_PASS`, `BLK_ROUTE_PASS`; файловый путь прошёл от IPC `OPEN` через `READ`.
- QMP: 11 чтений секторов / 5632 байта, 0 ошибок чтения, 0 записей и 0 FLUSH. SHA-256 fixture до/после одинаков: `a7990f7a25e74754cc139dd830e6403c276b231caeebd3758470e999cc565916`.
- Сохранённый результат: `qemu-acceptance-pass.json` (материал в рабочем архиве); сборка: `build-report.json` (материал в рабочем архиве).

Команды:

```powershell
python -X utf8 tools/host/build.py --platform-case blk-route --blk-request-lba 0 --blk-request-count 1 --blk-fixture-sectors 66581 --blk-repeat-requests 4 --blk-fs-multicluster --blk-fs-open-path-test --out TEMP/stage1005-open-path
python -X utf8 tools/host/qemu_acceptance.py --build TEMP/stage1005-open-path --qemu tools/qemu/qemu/qemu-system-x86_64.exe --timeout 20
```

## Границы результата

Это один положительный read-only путь к файлу в корневом каталоге FAT32-совместимого QEMU fixture. `--blk-fs-multicluster` здесь нужен как профиль запуска handle-режима; его отдельная матрица не являлась критерием данного запуска. Этап не подтверждает вложенные/произвольные каталоги, интегрированную матрицу ошибочных путей, TOCTOU и конкурентное изменение отображения, запись/долговечность, физический накопитель, SMP или полную K8-регрессию. SAFE-09 остаётся открыт.

## Файлы этапа

Новые файлы:

| Файл | Назначение | Строки / размер |
|---|---|---:|
| `src/apps/fs01_клиент_запроса.gsl` | CPL3-клиент OPEN(path) и READ через выданный page grant | 289 строк |
| `src/services/fs01_файловая_служба.gsl` | CPL3 FS-01: attach/copy/detach пути и read-only FAT32 lookup/read | 924 строки |
| `docs/stages/KERNEL_STAGE_1005.md` | Запись этапа в архив ОС | 57 строк |
| `docs/reports/control-center/SAFE-09-FS01-OPEN-PATH-1005.md` | Отчёт, прикреплённый к карточке Control Center | 57 строк |
| `TEMP/stage1005-open-path/qemu-acceptance-pass.json` | Полный PASS-отчёт QEMU | 72 560 байт |
| `TEMP/stage1005-open-path/build-report.json` | Манифест сборки и fingerprint | 32 923 байта |

Изменённые исходники и журналы относительно предэтапного snapshot `9489e689b42d0babc2b17310f70a42502e7d4dc6`:

| Файл | Изменение |
|---|---:|
| `src/kernel/core/platform_acceptance.gsl` | +5 / −4 строки |
| `tools/host/platform_check.py` | +32 / −15 строк |
| `CHANGELOG.md` | +4 / −0 строки |
| `docs/roadmap/KERNEL_ROADMAP.md` | +1 / −0 строк |
| `docs/roadmap/KERNEL_CHECKLIST.md` | +1 / −0 строк |

Сборочные артефакты и журнал запуска находятся в `TEMP/stage1005-open-path/`. Полная регрессия не запускалась.
