# Этап 439 — SAFE-04: неизвестный syscall с номером U64_MAX

**Состояние:** адресная проверка PASS; этап принят Codex в указанной границе. SAFE-04 целиком остаётся открытым.

## Цель

Проверить, что максимальное 64-битное значение номера syscall не обрезается, не вызывает fault и не попадает в другой обработчик. Новое назначение номера или расширение ABI не требовалось.

## Изменение

Два главных потока тестовых CPL3-компонентов вызывают неизвестный номер `18446744073709551615` (`U64_MAX`) с враждебными аргументами. Ядро журналирует входящий номер и возвращённый результат только в тестовом маркере 439; host-приёмка требует точную пару номер/результат для обоих потоков. Существующие проверки syscall 50, 81 и 999 сохранены.

## Проверка и результат

- Сборка: `python -X utf8 tools/host/build.py --out TEMP/stage439-safe04-unknown-syscall-max --platform-case scheduler-latency` — PASS.
- QEMU: `python -X utf8 tests/kernel/test_boot.py --build TEMP/stage439-safe04-unknown-syscall-max --timeout 180` — PASS.
- QEMU 11.1, q35/TCG, 128 МиБ, 1 CPU; загрузка дошла до штатного `KERNEL: halt`. SHA-256 образа: `7e1b0831516575a86e2cef068fd14c95ad532443443993c3cb92e268964a8994`.
- В гостевом журнале зафиксировано два вызова `U64_MAX`; каждый вернул `IPC_BAD_MESSAGE` (`18446744073709551592`). В той же приёмке syscall 50/81/999 вернули ожидаемые отказы.
- Продолжение планировщика/IPC: 16 из 16 ответов; созданы и завершены 3 компонента; освобождено 50 страниц по ledger `[14,18,18]`; faults=0, остаточных registry-ссылок и device leases=0.

## Границы

Проверены только главные CPL3-потоки в профиле `scheduler-latency` на одном CPU. Это не закрывает SAFE-04 целиком, не подтверждает SMP и не заменяет полную K8-регрессию. syscall `U64_MAX` остаётся неизвестным и не добавляется в ABI.

Предэтапный Office Git snapshot: `7d200e633a6a6e567375f560c39a10b1c3372951` (`backup/stage-snapshots`). До правильного снимка был по ошибке создан дополнительный snapshot с меткой `--help` (`f02072ac3bb66e978757e568eddd41fed1c40ddf`); он не изменял рабочую папку и оставлен в истории Git, а этот этап опирается на следующий корректно подписанный snapshot.

## Файлы

Изменённые файлы (добавлено/удалено относительно предэтапного snapshot):

| Файл | Назначение | Строки + / − |
|---|---|---:|
| `src/drivers/platform_scheduler_latency.gsl` | Проверка U64_MAX в госте / ядре / host-приёмке | 2 / 1 |
| `src/kernel/core/platform_runtime.gsl` | Проверка U64_MAX в госте / ядре / host-приёмке | 4 / 0 |
| `tools/host/platform_check.py` | Проверка U64_MAX в госте / ядре / host-приёмке | 4 / 2 |
| `CHANGELOG.md` | Запись этапа | 7 / 0 |
| `docs/roadmap/KERNEL_ROADMAP.md` | Текущая и предыдущая контрольные точки | 2 / 2 |
| `docs/roadmap/KERNEL_CHECKLIST.md` | Текущая контрольная точка | 1 / 1 |
| `docs/structure/CONTROL_CENTER.md` | Исправлено описание архива: в нём только номерные отчёты KERNEL_STAGE | 2 / 2 |

Документы этапа: `CHANGELOG.md` — добавлена запись о результате; `docs/roadmap/KERNEL_ROADMAP.md` и `docs/roadmap/KERNEL_CHECKLIST.md` — текущая точка обновлена на 439, SAFE-04 оставлен открытым.

Артефакты сборки и QEMU находятся в `TEMP/stage439-safe04-unknown-syscall-max/`. Их пути, назначение, размеры и число строк текстовых файлов перечислены в `artifact-inventory.csv` (материал в рабочем архиве). Важные файлы: `platform-report.json` (машинная приёмка), `boot-report.json` (QEMU и состояние загрузки), `boot.log` (гостевые маркеры), `guseva-p0.img` (образ ОС), `BOOTX64.EFI` (UEFI-образ), `screen.png` и `screen.ppm` (снимки гостя).

Новые файлы этапа:

| Файл | Назначение | Строк |
|---|---|---:|
| `docs/stages/KERNEL_STAGE_439.md` | Этот отчёт этапа | 52 |
| `docs/reports/control-center/SAFE-04-UNKNOWN-SYSCALL-MAX-439.md` | Отчёт карточки Центра | 25 |
| `TEMP/stage439-safe04-unknown-syscall-max/artifact-inventory.csv` | Пути, назначение, байты и строки всех файлов сборки/QEMU | 101 |

