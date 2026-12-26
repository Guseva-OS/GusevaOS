# Этап 467 — SAFE-04: квотный отказ syscall 35 при отказе PMM вернуть таблицу

**Результат: PASS, принят Codex по целевому CPL3/QEMU-критерию. SAFE-04 в целом остаётся открытым.**

## Критерий

При реальном отказе квоты на кадр данных и однократном отказе PMM вернуть только что созданную пустую leaf page table проверить, что syscall 35 не публикует PTE и метаданные отображения, а оставшаяся таблица видима и учтена. Затем повторить отображение того же VA, проверить zero-fill и очистить mapping/таблицу до исходного учёта. ABI не менять.

## Реализация

- В `src/kernel/core/platform_runtime.gsl` сохранено поведение отката syscall 35: если PMM не принимает возврат новой leaf table, PDE остаётся достижимым, таблица остаётся заряженной владельцу, а PTE, map address/frame, bitmap и reverse entry не публикуются.
- В профиле `scheduler-latency` тестовый CPL3-компонент задаёт реальную квоту syscall 18 и проходит совмещённую ветвь отказа, затем повторный mapping и освобождение.
- В `tools/host/platform_check.py` добавлены проверки машинного снимка отката и повторной очистки.
- ABI syscall не менялся; это тестовая политика профиля, не специальное полномочие общего ядра.

## Проверка

Свежая сборка из канонической папки:

```powershell
python -X utf8 tools/host/build.py --platform-case scheduler-latency --out TEMP/stage467-safe04-syscall35-quota-rollback-fail-current
python -X utf8 tools/host/qemu_acceptance.py --build TEMP/stage467-safe04-syscall35-quota-rollback-fail-current --timeout 240
```

Обе команды завершились с кодом 0; сборка и QEMU acceptance — `PASS`. QEMU 11.1.0, q35/TCG, 128 МиБ, 1 CPU; `cpu_halted=true` является штатным концом профиля. `platform-report.json` подтвердил: владелец 65538, цель 34361839616, отказ квоты `IPC_LIMIT`; PDE сохранён и заряжен, PTE/map/reverse/bitmap отсутствуют; число страниц владельца 47, свободных кадров до/после отказа 18850/18849, PMM release failures 0→1. Повторное отображение и cleanup возвратили учёт к baseline. В полном целевом профиле создано 3 компонента, возвращено 648 страниц, faults=0, остаточные registry references=0, device leases=0, thread quotas=0.

- Образ SHA-256: `042ee52882feebc7f6e26d519f6ec40cd43d312180690a5b77c4da15b309ad48`.
- EFI SHA-256: `fa0a5bd2250f97fcbf608774cb8e9cc303a188dfe2354a55f5bd192d5bba10d9`.
- Размеры: `guseva-p0.img` 17 825 792 байта; `BOOTX64.EFI` 1 290 752 байта; `screen.png` 29 656 байт.
- Отчёты и UART: `TEMP/stage467-safe04-syscall35-quota-rollback-fail-current/`; полный индекс 100 артефактов — `TEMP/stage467-safe04-syscall35-quota-rollback-fail-current/artifact-index.txt` (101 строка).

## Файлы

Относительно предэтапного Office Git snapshot `0c97cde6884a2d2b1eac1ae5a57c1749f57388a0`:

| Файл | Назначение | Изменение |
|---|---|---:|
| `src/kernel/core/platform_runtime.gsl` | Откат/учёт syscall 35 и CPL3-снимок | +105 / −1 строка |
| `src/drivers/platform_scheduler_latency.gsl` | Гостевой сценарий этапа | +82 строки |
| `tools/host/platform_check.py` | Проверка отчёта и инвариантов этапа | +84 строки |
| `docs/stages/KERNEL_STAGE_467.md` | Этот отчёт этапа | новый файл, 49 строк |
| `docs/reports/control-center/SAFE-04-SYSCALL35-QUOTA-ROLLBACK-FAIL-467.md` | Краткое свидетельство для карточки Центра | новый файл, 19 строк |
| `TEMP/stage467-safe04-syscall35-quota-rollback-fail-current/artifact-index.txt` | Пути, типы и размеры всех файлов целевой сборки и QEMU | новый файл, 101 строка |
| `CHANGELOG.md` | Запись результата этапа | +8 строк |
| `docs/roadmap/KERNEL_ROADMAP.md` | Актуальная точка дорожной карты | 1 строка заменена |

## Границы результата

Подтверждён один CPL3/QEMU-профиль на одном CPU с однократным отказом PMM возвратить пустую таблицу. Этап не доказывает SMP-безопасность, полную K8-регрессию, поведение физического оборудования или завершение всего SAFE-04.
