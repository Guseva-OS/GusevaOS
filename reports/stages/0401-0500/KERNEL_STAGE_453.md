# Этап 453 — SAFE-04: отсутствующая PTE внутри стека syscall 73

**Результат: PASS в целевом CPL3/QEMU-профиле.** Предэтапный Office Git backup: `eec605b5583e036c4cfc436d8e7da72758c45e0a` (`office/backup/stage-snapshots`). SAFE-04 остаётся открытым.

## Цель и ход проверки

Проверить, что syscall 73 не принимает стек, если внутри заявленного диапазона 16 страниц отсутствует одна PTE, и что отказ не занимает слот потока и не портит состояние владельца.

Каждый из двух CPL3-компонентов освободил среднюю страницу стека по адресу `base + 7 × 4096` через syscall 36. Вызов syscall 73 с диапазоном 65 536 байт вернул `IPC_BAD_POINTER`. Затем тот же адрес был отображён syscall 35, а повторный вызов syscall 73 вернул `1`. Проверка сохранила прежние граничные отказы, квоту занятого слота (`IPC_LIMIT`), завершение/повторное использование потока и IPC soak 16/16.

## Найденная и исправленная ошибка учёта

Первый QEMU-прогон показал, что гостевые проверки PTE проходят, но итоговая host-проверка обнаруживает разницу: component release ledger `[14,34,34]` суммировался в 82, тогда как глобальный `released pages` оставался 80. Два отсутствующих в глобальном счётчике освобождения соответствовали явным syscall 36 двух CPL3-компонентов.

В syscall 36 добавлено увеличение глобального `state[112]` после успешного возврата владельческого PMM-кадра и после успешного освобождения ставшей пустой таблицы страниц. Счётчик меняется только после фактического успешного `pmm_release`; проверка host сохранена строгой и теперь требует итог 82 и равенство ledger.

## Проверка

```powershell
python -m py_compile tools/host/platform_check.py
python -X utf8 tools/host/build.py --out TEMP/stage453-safe04-syscall73-pte-hole --platform-case scheduler-latency
python -X utf8 tools/host/qemu_acceptance.py --build TEMP/stage453-safe04-syscall73-pte-hole --timeout 240
```

Сборка и свежая QEMU-приёмка: **PASS**, QEMU 11.1.0, q35/TCG, 128 МиБ, 1 CPU. Образ SHA-256: `b9c194b76012ec707cbea4fb458126184758e9746b22fe076eb03237ff4be937`. Итог: 3 компонента, 2 worker, 16/16 IPC, 82 освобождённые страницы (`[14,34,34]`), все thread quota — 0, faults — 0, остаточные registry references/device leases — 0. Оба тестовых владельца подтвердили `IPC_BAD_POINTER` при дыре PTE и успешное создание после восстановления.

## Изменённые файлы

| Файл | Назначение | Строк сейчас | Дельта к предэтапному снимку |
|---|---|---:|---:|
| `src/drivers/platform_scheduler_latency.gsl` | CPL3-проба: освободить среднюю PTE, проверить отказ, восстановить отображение и повторить syscall 73. | 182 | +10 / −2 |
| `src/kernel/core/platform_runtime.gsl` | Общий счётчик страниц обновляется при успешном возврате кадра и пустой таблицы страниц через syscall 36. | 3216 | +12 / −8 |
| `tools/host/platform_check.py` | Проверяет точный результат проверки PTE и согласованность общего и покомпонентного ledgers. | 2074 | +22 / −15 |
| `docs/roadmap/KERNEL_CHECKLIST.md` | Актуальная точка SAFE-04; пункт SAFE-04 оставлен открытым. | 714 | +2 / −2 |
| `CHANGELOG.md` | История этапа и ограничений. | 2927 | +8 / −0 |

## Созданные отчёты и машинные результаты

| Файл | Назначение | Строки / размер |
|---|---|---:|
| `docs/stages/KERNEL_STAGE_453.md` | Отчёт этапа | 55 строк |
| `docs/reports/control-center/SAFE-04-SYSCALL73-STACK-PTE-HOLE-453.md` | Отчёт карточки Control Center | 43 строк |
| `TEMP/stage453-safe04-syscall73-pte-hole/platform-report.json` | CPL3-сценарий и resource ledger | 271 строк / 6,022 байт |
| `TEMP/stage453-safe04-syscall73-pte-hole/boot-report.json` | Сводный результат QEMU и fingerprint | 957 строк / 46,457 байт |
| `TEMP/stage453-safe04-syscall73-pte-hole/build-report.json` | Свежая сборка и toolchain | 197 строк / 25,302 байт |
| `TEMP/stage453-safe04-syscall73-pte-hole/boot.log` | Гостевой UART, включая SAFE-04-453 | 418 строк / 16,914 байт |
| `TEMP/stage453-safe04-syscall73-pte-hole/guseva-p0.img` | Проверенный загрузочный образ, SHA-256 `b9c194b76012ec707cbea4fb458126184758e9746b22fe076eb03237ff4be937` | 17,825,792 байт |
| `TEMP/stage453-safe04-syscall73-pte-hole/platform-app.gup` | CPL3-пакет проверки | 10,736 байт |
| `TEMP/stage453-safe04-syscall73-pte-hole/screen.png` | Снимок QEMU | 29,656 байт |

Каталог сборки также содержит сгенерированные объектные файлы, снимки состояния и UART/CPU-диагностику; полный перечень артефактов находится в `TEMP/stage453-safe04-syscall73-pte-hole/`.

## Границы результата

Это адресная проверка syscall 73/36 на одном CPU в QEMU. Она не закрывает SAFE-04 целиком и не подтверждает SMP, гонки PTE или полную K8-регрессию. ABI не менялся.
