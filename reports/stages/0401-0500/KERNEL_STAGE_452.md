# Этап 452 — SAFE-04: приём максимального стека syscall 73

**Результат: PASS в целевом CPL3/QEMU-профиле.** Это продолжение SAFE-04, без нового пункта плана. Предэтапный Office Git snapshot: `96f5bb74c1e0426313b3dfb4be5f276fb173ee21` (`office/backup/stage-snapshots`).

## Цель и сценарий

Проверить положительную границу syscall 73: компонент заранее отображает 16 смежных пользовательских RW/NX-страниц, затем просит создать поток со стеком ровно 65 536 байт. Сценарий дополнительно сохраняет отрицательные проверки этапов 447–451, отказ по занятому слоту, повторное использование слота и полное освобождение ресурсов.

Каждый из двух CPL3 worker-компонентов отобразил 15 страниц по явным адресам syscall 35; шестнадцатая страница уже выделялась тем же компонентом в предыдущих проверках. Гостевой код проверил адрес возврата каждого выделения. Затем syscall 73 принял диапазон `base=35433414656`, `length=65536` и вернул `1` в обоих компонентах. Это подтверждает, что существующая проверка ядра прошла по всем 16 PTE; код обработчика и ABI ядра не менялись.

Повторный запрос при занятом слоте вернул `IPC_LIMIT`; после завершения дочернего потока слот использовался повторно со стеком в одну страницу. Отказные описатели (нулевая длина, база `+1`, 4097 и 69632 байта) и RW/NX-страница как точка входа сохранили `IPC_BAD_POINTER`.

## Проверка

```powershell
python -m py_compile tools/host/platform_check.py
python -X utf8 tools/host/build.py --out TEMP/stage452-safe04-syscall73-stack-max --platform-case scheduler-latency
python -X utf8 tools/host/qemu_acceptance.py --build TEMP/stage452-safe04-syscall73-stack-max --timeout 240
```

Сборка и гостевая приёмка: **PASS** — QEMU 11.1.0, q35/TCG, 128 МиБ, 1 CPU; CPL3-профиль `scheduler-latency`. SHA-256 образа: `e55a65df01ca30b16c1706d6a8fcb581dd7f05be14ae17a6dac9077149399776`.

Машинный отчёт подтверждает два максимальных стека по 16 страниц, `16/16` IPC-ответов, три компонента, возврат 80 страниц (`[14,33,33]`), thread quota во всех 32 слотах `0`, faults `0`, остаточные registry references и device leases `0`. Проверка `build_state.validate()` прошла для этого образа.

## Изменённые файлы

| Файл | Изменение этапа | Строк сейчас |
|---|---:|---:|
| `src/drivers/platform_scheduler_latency.gsl` | +13 / −5 | 174 |
| `src/kernel/core/platform_runtime.gsl` | +8 / −8 | 3212 |
| `tools/host/platform_check.py` | +26 / −17 | 2067 |
| `docs/roadmap/KERNEL_CHECKLIST.md` | +2 / −2 | 714 |
| `CHANGELOG.md` | +8 / −0 | 2919 |

## Созданные отчёты и результаты

| Файл | Назначение | Строки / размер |
|---|---|---:|
| `docs/stages/KERNEL_STAGE_452.md` | Отчёт этапа и его ограничения | 53 строки |
| `docs/reports/control-center/SAFE-04-SYSCALL73-MAX-STACK-452.md` | Связанный отчёт Центра разработки | 42 строки |
| `TEMP/stage452-safe04-syscall73-stack-max/platform-report.json` | Машинные результаты CPL3, syscall 73 и очистки | 257 строк / 5 335 байт |
| `TEMP/stage452-safe04-syscall73-stack-max/boot-report.json` | Итог загрузки и QEMU | 927 строк / 44 542 байта |
| `TEMP/stage452-safe04-syscall73-stack-max/boot.log` | Журнал гостя, включая точные аргументы syscall 73 | 402 строки / 16 374 байта |
| `TEMP/stage452-safe04-syscall73-stack-max/build-report.json` | Входы сборки, toolchain и fingerprint | 197 строк / 25 302 байта |
| `TEMP/stage452-safe04-syscall73-stack-max/guseva-p0.img` | Проверенный загрузочный образ | 17 825 792 байта |
| `TEMP/stage452-safe04-syscall73-stack-max/platform-app.gup` | Гостевой CPL3-пакет | 10 632 байта |
| `TEMP/stage452-safe04-syscall73-stack-max/screen.png` | Снимок экрана QEMU | 29 656 байт |

Прочие объектные файлы и диагностические дампы лежат в том же каталоге сборки `TEMP/stage452-safe04-syscall73-stack-max/`; их полный состав перечислен в каталоге сборки. Временный JSON для создания карточки Центра удалён после использования.

## Границы

Принята только адресная проверка syscall 73 на одном QEMU CPU. Это не закрывает SAFE-04, SMP или полную регрессию K8; политика максимального стека ограничена имеющимся контрактом `65536` байт. ABI не расширялся. Следующий участок SAFE-04 определяется оставшимися публичными syscall и их непроверенными границами.
