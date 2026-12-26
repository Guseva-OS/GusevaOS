# Этап 440 — SAFE-04: отказ незарезервированного syscall 0

**Решение Codex: принять адресную проверку; SAFE-04 остаётся открытым.** Перед этапом создан резерв Office Git `32a979b6348c64ce1bdebc771114ebee5ae188ba` (`office/backup/stage-snapshots`). Код чек-листа — SAFE-04; номер 440 является номером отчёта, а не новым пунктом плана.

## Результат

В целевом профиле два главных и два дочерних CPL3-потока вызвали syscall `0` с враждебными аргументами. Главные потоки получили `IPC_BAD_MESSAGE` (`18446744073709551592`); дочерние потоки получили `IPC_DENIED` (`18446744073709551599`) по allowlist. Вызов syscall 75 после отказа вернул kernel-owned индекс `0`/`1` и переданные результаты отказа; host-приёмка сверила все четыре строки.

После проверки прошёл обычный двухпоточный scheduler soak: `16/16` IPC-ответов, 3 компонента, возврат 50 страниц (`[14,18,18]`), `faults=0`, остаточных ссылок реестра и device leases нет. Syscall 50, 81, 999 и `U64_MAX` остались в профиле и сохранили ожидаемое поведение. В `p_syscall` для номера 50 есть только диагностический маркер: он не меняет исходный `IPC_BAD_MESSAGE` и не реализует операцию ABI. Для READY супервизор использует IPC receive через syscall 7. ABI не расширялся.

## Проверка

```powershell
python -X utf8 tools/host/build.py --out TEMP/stage440-safe04-unknown-syscall-zero --platform-case scheduler-latency
python -X utf8 tests/kernel/test_boot.py --build TEMP/stage440-safe04-unknown-syscall-zero --timeout 180
```

Сборка и QEMU: **PASS** — QEMU 11.1.0, q35/TCG, 128 МиБ, 1 CPU. Образ SHA-256: `7f58a106cf518455943827339898f7f0e9dbea1842220ce893f3ea4f843a1979`. Машинная проверка: syscall 0 возвратил `IPC_BAD_MESSAGE` двум главным потокам и `IPC_DENIED` двум дочерним; идентификаторы потоков после этого равны 0 и 1 соответственно.

## Изменённые файлы

| Путь | Назначение | Строки сейчас | Изменение этапа |
|---|---|---:|---:|
| `src/drivers/platform_scheduler_latency.gsl` | Вызов syscall 0 из CPL3 и проверка результата через syscall 75 | 126 | +1 строка вызова; 1 строка аргумента syscall 75 обновлена |
| `tools/host/platform_check.py` | Точная сверка четырёх результатов и экспорт машинных данных | 1905 | +1 поле отчёта; ожидаемое значение arg2 уточнено |
| `docs/roadmap/KERNEL_ROADMAP.md` | Текущая точка дорожной карты | 317 | 1 абзац обновлён |
| `docs/roadmap/KERNEL_CHECKLIST.md` | Текущая точка и след SAFE-04 | 693 | 2 записи обновлены |
| `CHANGELOG.md` | Запись фактического результата этапа | 2831 | добавлена запись этапа |
| `docs/stages/KERNEL_STAGE_440.md` | Решение, границы и результат этапа | 51 | создано |
| `docs/reports/control-center/SAFE-04-UNKNOWN-SYSCALL-ZERO-440.md` | Карточка и отчёт для Центра разработки | 24 | создано |
| `TEMP/stage440-safe04-unknown-syscall-zero/artifact-inventory.md` | Перечень 99 артефактов сборки с назначением, строками и размерами | 105 | создано |

Файлы генерации компилятора не редактировались вручную. Полный список выходных файлов находится в инвентаре артефактов (материал в рабочем архиве).

## Артефакты приёмки

| Путь | Назначение | Строки / размер |
|---|---|---:|
| `TEMP/stage440-safe04-unknown-syscall-zero/platform-report.json` | Проверенные syscall, IPC и очистка | 121 строка / 2229 байт |
| `TEMP/stage440-safe04-unknown-syscall-zero/boot-report.json` | QEMU и загрузочная приёмка | 590 строк / 29185 байт |
| `TEMP/stage440-safe04-unknown-syscall-zero/boot.log` | Гостевой журнал | 202 строки / 9466 байт |
| `TEMP/stage440-safe04-unknown-syscall-zero/build-report.json` | Конфигурация сборки | 197 строк / 25302 байта |
| `TEMP/stage440-safe04-unknown-syscall-zero/guseva-p0.img` | Проверенный образ | 17825792 байта |
| `TEMP/stage440-safe04-unknown-syscall-zero/platform-app.gup` | Тестовый CPL3-пакет | 9824 байта |
| `TEMP/stage440-safe04-unknown-syscall-zero/platform-state.bin` | Счётчики освобождения | 65536 байт |
| `TEMP/stage440-safe04-unknown-syscall-zero/platform-registry.bin` | Снимок ссылок реестра | 4096 байт |
| `TEMP/stage440-safe04-unknown-syscall-zero/memory-map.bin` | Карта физической памяти | 4800 байт |

## Границы

Это адресная проверка SAFE-04 на одном QEMU CPU; она не закрывает полный SAFE-04, SMP или контрольную регрессию K8. Номер syscall 0 не резервировался и ABI не менялся. Syscall 50 также остаётся свободным; его добавление оправдано только конкретной согласованной функцией и ABI-контрактом.
