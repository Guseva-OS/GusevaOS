# Этап 457 — SAFE-04: атомарный отказ syscall 36 при ошибке PMM

**Результат: PASS в целевом CPL3/QEMU-профиле.** Предэтапный Office Git backup: `302d6e0321d0de8feb43cafcd3bd55c4a3f1a075` (`office/backup/stage-snapshots`). SAFE-04 остаётся открытым.

## Цель и исправление

Проверить отказ `p_memory_release`, когда PMM не принимает возврат физического кадра. До исправления процедура очищала PTE перед `pmm_release`; ошибка PMM могла оставить страницу недоступной при сохранённых владельческой карте и учёте.

Теперь при отказе ядро восстанавливает исходную PTE и повторно активирует корень таблиц процесса, чтобы не оставить устаревшее состояние TLB. Проверка с одноразовым отказом доступна только при доверенном профиле `scheduler-latency` (mode 55); при запуске остальных профилей kernel-state флаг сбрасывается. Обычный syscall ABI не расширялся.

## Результат CPL3 и QEMU

Оба worker-компонента (`65538`, `65539`) выполнили последовательность `17,35,17,36,17,36,17` по адресу `35429285888`:

| Проверка на владельца | Результат |
|---|---|
| Первый syscall 36 с инъецированным отказом PMM | `IPC_STALE` (`18446744073709551593`) |
| Page usage после отказа | Не изменился |
| Доступ к отображению после отказа | Маркер `457458` успешно прочитан и записан |
| Повторный syscall 36 | `0` |
| Возвращено после успешной попытки | 2 страницы: кадр и пустая leaf page table |

Host-приёмка сверила последовательность и результаты для обоих владельцев. Сборка — PASS. QEMU 11.1, q35/TCG, 128 МиБ, 1 CPU — PASS; 16/16 IPC, возвращено 109 страниц (`[15,47,47]`), faults, thread quotas, registry references и device leases — 0. SHA-256 образа: `e4df89215a706d69615d23de8be11121ff2e079d488f7302c347367880289a98`.

```powershell
python -X utf8 tools/host/build.py --out TEMP/stage457-safe04-syscall36-pmm-failure --platform-case scheduler-latency
python -X utf8 tools/host/qemu_acceptance.py --build TEMP/stage457-safe04-syscall36-pmm-failure --timeout 240
```

## Изменённые исходники

Сравнение с предэтапным снимком `302d6e0321d0de8feb43cafcd3bd55c4a3f1a075`:

| Путь | Назначение | Изменение строк |
|---|---|---:|
| `src/kernel/core/kernel.gsl` | Одноразовый точечный отказ PMM для адресного теста | +9 / −1 |
| `src/kernel/core/platform_runtime.gsl` | Откат PTE при отказе и проверка разрешённого профиля | +39 / −2 |
| `src/kernel/core/platform_acceptance.gsl` | Сброс и установка флага только для mode 55 | +3 / −0 |
| `tools/host/platform_check.py` | Строгая проверка отказа, сохранения доступа и повторной очистки | +48 / −0 |
| `CHANGELOG.md` | Краткая запись результата | +7 / −4 |
| `docs/roadmap/KERNEL_CHECKLIST.md` | Текущая точка и запись этапа в SAFE-04 | +2 / −7 |
| `docs/roadmap/KERNEL_ROADMAP.md` | Текущая точка дорожной карты | +1 / −1 |
| `docs/stages/KERNEL_STAGE_457.md` | Этот отчёт | создан, 60 строк |
| `docs/reports/control-center/SAFE-04-SYSCALL36-PMM-FAIL-457.md` | Результат карточки Control Center | создан, 9 строк |

## Машинные артефакты

Все артефакты находятся в `TEMP/stage457-safe04-syscall36-pmm-failure/`:

| Файл | Размер |
|---|---:|
| `platform-report.json` | 447 строк / 10 068 байт |
| `boot-report.json` | 1 555 строк / 68 183 байта |
| `build-report.json` | 197 строк / 25 302 байта |
| `boot.log` | 840 строк / 28 778 байт |
| `guseva-p0.img` | 17 825 792 байта |
| `screen.png` | 29 656 байт |
| `screen.ppm` | 3 072 016 байт |

Проверка ограничена указанным профилем, одним CPU и QEMU. Она не закрывает SAFE-04, SMP, полную K8-регрессию или физическое оборудование.
