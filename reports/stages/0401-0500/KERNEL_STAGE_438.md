# Этап 438 — SAFE-04: проверка незарезервированного syscall 50

**Решение Codex: принять узкую адресную проверку; SAFE-04 остаётся открытым.** Предэтапный резерв Office Git: `7ae46700b0df62915a518c6624ae2bc5e458d03e` (`office/backup/stage-snapshots`). Syscall 50 в ABI не добавлялся.

## Результат

Syscall 50 отсутствует в таблице действующих вызовов и не имеет отдельного обработчика. Это свободный номер ABI, а не недостающая реализация уже объявленной функции. QEMU-профиль проверил поведение без резервирования номера:

- Два CPL3 главных потока вызвали syscall 50 и получили `IPC_BAD_MESSAGE` (`18446744073709551592`), штатный отказ диспетчера неизвестного номера.
- По политике allowlist дочерние потоки получили `IPC_DENIED` (`18446744073709551599`) для syscall вне разрешённого набора. Фактические результаты обоих вызовов переданы обратно через syscall 75 и проверены host-приёмкой.
- Проверки предыдущего этапа для syscall 81 и 999 сохранены; оба номера также вернули `IPC_BAD_MESSAGE` главным потокам.
- После сценария: 3 компонента созданы, 16/16 IPC-ответов получены, освобождено 50 страниц (учёт слотов 14/18/18), faults=0, остаточных ссылок реестра и device leases нет.

## Проверка

Свежая сборка и CPL3/QEMU-приёмка:

```powershell
python -X utf8 tools/host/build.py --out TEMP/stage438-safe04-syscall50 --platform-case scheduler-latency
python -X utf8 tests/kernel/test_boot.py --build TEMP/stage438-safe04-syscall50 --timeout 180
```

QEMU 11.1.0, q35/TCG, 128 МиБ, 1 CPU — **PASS**. Образ SHA-256: `639cf086779be4b30f92e720382a4cd2a0335430990ee2392a8ab1e45ca6f97a`. Пакет тестового приложения GUP1 v2: код 5640 байт, данные 4096 байт, общий размер 9800 байт.

Машинные результаты: `platform-report.json` (материал в рабочем архиве), `boot.log` (материал в рабочем архиве), `build-report.json` (материал в рабочем архиве). Сборка завершилась `KERNEL: halt`.

## Изменённые файлы и границы

- `src/drivers/platform_scheduler_latency.gsl` — syscall 50 добавлен к проверочным вызовам 81 и 999; результаты проверяются из CPL3.
- `src/kernel/core/platform_runtime.gsl` — диагностическая строка только для syscall 50; ABI и поведение вызова не изменены.
- `tools/host/platform_check.py` — проверка двух отказов syscall 50; сохранены проверки IPC и полного возврата ресурсов с учётом GUP-пакета v2.
- `tools/host/build_impl.py` — тестовый пакет `scheduler-latency` выбирает GUP1 v1/v2 по размеру кода и соблюдает предел версии 2.

## Созданные файлы и артефакты

| Путь | Назначение | Строки / размер |
|---|---|---:|
| `docs/stages/KERNEL_STAGE_438.md` | Решение и границы этапа | 59 строк |
| `docs/reports/control-center/SAFE-04-UNKNOWN-SYSCALL50-438.md` | Отчёт CRM с файлами и проверками | 53 строки |
| `TEMP/stage438-safe04-syscall50/platform-report.json` | Машинный результат host-приёмки | 90 строк / 1676 байт |
| `TEMP/stage438-safe04-syscall50/boot-report.json` | Итог проверки загрузки и QEMU | 555 строк / 28274 байта |
| `TEMP/stage438-safe04-syscall50/boot.log` | Гостевые события, включая syscall 50 | 198 строк / 9202 байта |
| `TEMP/stage438-safe04-syscall50/build-report.json` | Параметры сборки и SHA образа | 197 строк / 25302 байта |
| `TEMP/stage438-safe04-syscall50/guseva-p0.img` | Проверенный загрузочный образ | 17825792 байта |
| `TEMP/stage438-safe04-syscall50/platform-app.gup` | CPL3 пакет GUP1 v2 | 9800 байт |
| `TEMP/stage438-safe04-syscall50/platform-state.bin` | Снимок счётчиков освобождения | 65536 байт |
| `TEMP/stage438-safe04-syscall50/platform-registry.bin` | Снимок ссылок реестра | 4096 байт |
| `TEMP/stage438-safe04-syscall50/memory-map.bin` | Независимый снимок карты памяти | 4800 байт |
| `TEMP/stage438-safe04-syscall50/screen.png` | Скриншот гостя | 29656 байт |
| `TEMP/stage438-safe04-syscall50/screen.ppm` | Исходный снимок экрана QEMU | 3072016 байт |

Промежуточные `.obj`, `.exe`, дополнительные `.gup` и дампы страниц находятся в каталоге сборки `TEMP/stage438-safe04-syscall50/`.

Приёмка ограничена одним QEMU CPU и этим CPL3-профилем. Полный SAFE-04, K8, SMP, физическое оборудование и назначение syscall 50 не проверялись. Добавлять новый syscall следует только при наличии согласованной функции и ABI-контракта.

Изменённые строки относительно предэтапного резерва: GSL-драйвер `+3/−2`; runtime `+4`; `platform_check.py` `+4/−1`; `build_impl.py` `+4/−1`; CHANGELOG `+7`; roadmap `+2/−1`; checklist `+1/−1`.

Итоговый объём этого файла: 59 строк.

