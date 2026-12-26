# Этап 450 — SAFE-04: NX-страница как точка входа syscall 73

**Результат: PASS в целевом CPL3/QEMU-профиле.** Это подэтап существующего SAFE-04; новый пункт чек-листа или отдельная серия не создавались. Предэтапный Office Git snapshot: `a580392ad5ec22a403c2ad22040450c457c43b15`.

## Цель

Проверить, что syscall 73 принимает для точки входа только принадлежащую компоненту пользовательскую исполняемую страницу. Страница стека компонента отображена для чтения/записи с NX и должна оставаться допустимым стеком, но недопустимой точкой входа.

## Результат

- Два независимых CPL3 worker-компонента передали один и тот же адрес своей RW/NX-страницы стека как `entry` и `stack_base` syscall 73.
- В обоих случаях ядро вернуло `IPC_BAD_POINTER` (`18446744073709551615`). Host-приёмка сверила владельца, адреса, размер и фактический результат по последовательной гостевой трассе.
- Затем оба компонента создали поток штатно с `entry=0` (исходная исполняемая точка пакета); syscall 73 вернул `1`. Следовательно, отказ NX-странице не занял единственный дочерний слот и не израсходовал квоту.
- Существующие проверки unmapped entry/stack, отказа занятому слоту, повторного создания после выхода дочернего потока и повторного отказа по квоте также прошли.
- Итог профиля: 3 компонента, 2 worker-компонента по 2 потока, 16/16 IPC-ответов, 50 возвращённых страниц (`[14,18,18]`), 32 нулевые thread quota, faults=0, остаточные registry references и device leases=0.

## Проверка

```powershell
python -m py_compile tools/host/platform_check.py
python -X utf8 tools/host/build.py --out TEMP/stage450-safe04-syscall73-nx --platform-case scheduler-latency
python -X utf8 tools/host/qemu_acceptance.py --build TEMP/stage450-safe04-syscall73-nx --timeout 240
```

QEMU 11.1.0, q35 / TCG, 128 МиБ, 1 CPU — **PASS**. Образ SHA-256: `51c37d5ec7e15d5cd28c0bba6822cfc1ab7c2c22a1078745e136e7a98c60ef27`.

Машинный отчёт содержит по каждому worker точку входа `35433476096`, атрибут `component-owned RW/NX stack page`, ожидаемый и фактический код `IPC_BAD_POINTER`, а также результат штатного создания после отказа `1`. Гостевые трассы находятся в `TEMP/stage450-safe04-syscall73-nx/boot.log`.

## Изменения и ограничения

- `src/drivers/platform_scheduler_latency.gsl` — добавлена CPL3-проба NX entry и проверка успешного создания после отказа.
- `src/kernel/core/platform_runtime.gsl` — диагностическая трасса syscall 73 переключена с маркера этапа 449 на этап 450; обработчик и ABI не менялись.
- `tools/host/platform_check.py` — точная проверка последовательности NX отказа, штатного создания, квоты и переиспользования слота; результат NX внесён в `platform-report.json`.
- `CHANGELOG.md` и `docs/roadmap/KERNEL_CHECKLIST.md` — зафиксирован результат этапа в существующем SAFE-04. Пункт остаётся открытым.

Изменения относительно предэтапного снимка:

| Файл | Изменение | Строк в файле |
|---|---:|---:|
| `src/drivers/platform_scheduler_latency.gsl` | +6 / −2 | 159 |
| `src/kernel/core/platform_runtime.gsl` | +8 / −8 | 3212 |
| `tools/host/platform_check.py` | +28 / −16 | 2049 |
| `CHANGELOG.md` | +8 / −0 | 2903 |
| `docs/roadmap/KERNEL_CHECKLIST.md` | +2 / −1 | 713 |

Это адресная однопроцессорная проверка syscall 73. Она не закрывает SAFE-04 целиком, не проверяет SMP-конкуренцию и не заменяет полную K8-регрессию.

## Созданные файлы

| Путь | Назначение | Строк |
|---|---|---:|
| `docs/stages/KERNEL_STAGE_450.md` | Этот отчёт | 61 |
| `docs/reports/control-center/SAFE-04-SYSCALL73-NX-450.md` | Итог и проверяемые шаги для карточки Центра | 32 |
| `TEMP/stage450-safe04-syscall73-nx/platform-report.json` | Машинная host-приёмка с результатами NX entry | 183 |
| `TEMP/stage450-safe04-syscall73-nx/boot-report.json` | Итоговый QEMU-отчёт | 723 |
| `TEMP/stage450-safe04-syscall73-nx/boot.log` | Гостевые диагностические события | 272 |
| `TEMP/stage450-safe04-syscall73-nx/build-report.json` | Свежая сборка и SHA-256 образа | 197 |
| `TEMP/stage450-safe04-syscall73-nx/guseva-p0.img` | Проверенный загрузочный образ | 17 825 792 байта |
| `TEMP/stage450-safe04-syscall73-nx/BOOTX64.EFI` | UEFI-образ сборки | 1 164 288 байт |

Итоговый объём отчёта указан числом строк в таблице выше.
