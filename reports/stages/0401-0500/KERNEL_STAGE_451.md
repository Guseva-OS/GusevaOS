# Этап 451 — SAFE-04: границы описателя стека syscall 73

**Результат: PASS в целевом CPL3/QEMU-профиле.** Продолжение существующего SAFE-04; новый пункт чек-листа не создавался. Предэтапный Office Git snapshot: `dfb0b4dfb10a878e3f28eb131cab6414ee724e61`.

## Цель

Проверить граничные параметры стека нового потока: база должна быть выровнена по странице, длина — ненулевой и кратной 4096 байтам, размер — не более 65536 байт. Отказ должен происходить до создания потока и списания квоты.

## Результат

Два независимых CPL3 worker-компонента передали syscall 73 четыре неверных описателя стека. Для каждой пробы ядро вернуло `IPC_BAD_POINTER` (`18446744073709551615`):

| Проба | База стека | Размер | Результат |
|---|---:|---:|---|
| Нулевая длина | `35433476096` | 0 | `IPC_BAD_POINTER` |
| Невыровненная база | `35433476097` | 4096 | `IPC_BAD_POINTER` |
| Длина не кратна странице | `35433476096` | 4097 | `IPC_BAD_POINTER` |
| Больше предела 16 страниц | `35433476096` | 69632 | `IPC_BAD_POINTER` |

После всех отказов оба компонента штатно создали поток с базой `35433476096`, размером 4096 и результатом `1`. Это подтверждает, что невалидные описатели не заняли слот и не израсходовали квоту. Сохранены проверки активного слота (`IPC_LIMIT`) и повторного создания после завершения потока.

Итог профиля: 3 компонента, 2 worker-компонента, 16/16 IPC-ответов, 50 возвращённых страниц (`[14,18,18]`), все 32 thread quota равны 0, faults=0, остаточные registry references и device leases=0.

## Проверка

```powershell
python -m py_compile tools/host/platform_check.py
python -X utf8 tools/host/build.py --out TEMP/stage451-safe04-syscall73-stack-descriptor --platform-case scheduler-latency
python -X utf8 tools/host/qemu_acceptance.py --build TEMP/stage451-safe04-syscall73-stack-descriptor --timeout 240
```

QEMU 11.1.0, q35 / TCG, 128 МиБ, 1 CPU — **PASS**. Образ SHA-256: `3aff5bbda7fd6111b07773aa463a3421a50b112f99ac96635d310382ae04edfa`.

## Изменения и ограничения

Логика syscall 73 и ABI не менялись; расширены CPL3-профиль и host-проверка. Изменения относительно предэтапного снимка:

| Файл | Изменение | Строк в файле |
|---|---:|---:|
| `src/drivers/platform_scheduler_latency.gsl` | +10 / −3 | 166 |
| `src/kernel/core/platform_runtime.gsl` | +8 / −8 | 3212 |
| `tools/host/platform_check.py` | +26 / −17 | 2058 |
| `CHANGELOG.md` | +8 / −0 | 2911 |
| `docs/roadmap/KERNEL_CHECKLIST.md` | +2 / −1 | 714 |

Это адресная проверка одного CPU. Она не закрывает SAFE-04, SMP-конкуренцию или полную K8-регрессию.

## Созданные файлы

| Путь | Назначение | Строк / размер |
|---|---|---:|
| `docs/stages/KERNEL_STAGE_451.md` | Этот отчёт | 61 |
| `docs/reports/control-center/SAFE-04-SYSCALL73-STACK-451.md` | Отчёт карточки Центра | 33 |
| `TEMP/stage451-safe04-syscall73-stack-descriptor/platform-report.json` | Машинная host-приёмка | 243 строки / 4991 байт |
| `TEMP/stage451-safe04-syscall73-stack-descriptor/boot-report.json` | QEMU-отчёт | 823 строки / 36666 байт |
| `TEMP/stage451-safe04-syscall73-stack-descriptor/boot.log` | Гостевой журнал | 312 строк / 12590 байт |
| `TEMP/stage451-safe04-syscall73-stack-descriptor/build-report.json` | Параметры свежей сборки и SHA-256 | 197 строк / 25302 байта |
| `TEMP/stage451-safe04-syscall73-stack-descriptor/guseva-p0.img` | Проверенный загрузочный образ | 17 825 792 байта |
| `TEMP/stage451-safe04-syscall73-stack-descriptor/BOOTX64.EFI` | UEFI-образ сборки | 1 164 800 байт |

Итоговый объём отчёта: 61 строка.
