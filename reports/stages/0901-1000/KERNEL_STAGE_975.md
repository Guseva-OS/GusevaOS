# Этап 975 — SAFE-09 / BLK-01: read-back сверка неопределённой ATA WRITE

**Результат: PASS в ограниченной UP/QEMU-приёмке. SAFE-09 остаётся открыт.** Один функциональный блок объединяет четыре отказных профиля записи и сверки в госте.

## Критерий

После неопределённого результата WRITE/FLUSH драйвер делает не более одного read-back сектора. Повторный FLUSH разрешён только при точном совпадении сектора с сохранённым payload; WRITE повторно не отправляется. При ошибке/несовпадении read-back запрос остаётся неуспешным, исходный пользовательский буфер восстанавливается, latch неопределённой записи остаётся установлен.

## Изменения

- `src/drivers/platform_device.gsl`: добавлены volatile scratch исходного сектора, полное сравнение read-back, отдельные статусы сверки и однократный FLUSH-only retry. WRITE EIO с несовпадающим старым содержимым не повторяется; при подтверждённом совпадении WRITE не повторяется, а FLUSH может быть повторён один раз.
- `src/services/fs01_файловая_служба.gsl` и `src/kernel/core/platform_acceptance.gsl`: сквозной test-only маршрут одного сектора передаёт результат reconciliation и проверяет клиентский исход.
- `tools/host/build_impl.py`, `tools/host/qemu_acceptance.py`, `tools/host/platform_check.py`: добавлены четыре режима приёмки и проверки гостевых маркеров, QMP I/O и результата клиента.
- Временные диагностические байты из драйверного журнала удалены перед финальной матрицей.

## Финальная матрица

Исходник после очистки журнала пересобран для каждого профиля. Все четыре команды QEMU acceptance завершились с кодом 0: QEMU 11.1.0, q35/TCG, UEFI, UP, 128 МиБ.

| Профиль | Гостевой исход | QMP и состояние |
|---|---|---|
| WRITE EIO | `ATA_WRITE_UNCERTAIN_UNRESOLVED_PASS`; клиент FAILED/status=6/count=0; входной буфер восстановлен | 1 failed WRITE, 0 write bytes, 1 read/512 Б; базовый fixture SHA-256 совпал |
| FLUSH EIO | `ATA_WRITE_UNCERTAIN_RECOVERY_PASS`; точное read-back, один FLUSH-only retry; COMPLETED/status=5/count=1 | 1 WRITE/512 Б + 1 read/512 Б; 1 failed FLUSH |
| WRITE timeout | `ATA_WRITE_UNCERTAIN_RECOVERY_PASS`; точное read-back, без повторной WRITE; COMPLETED/status=5/count=1 | 1 WRITE/512 Б + 1 read/512 Б |
| FLUSH timeout | `ATA_WRITE_UNCERTAIN_RECOVERY_PASS`; точное read-back, один FLUSH-only retry; COMPLETED/status=5/count=1 | 1 WRITE/512 Б + 1 read/512 Б |

Во всех четырёх случаях запущено 4 CPL3-компонента, возвращена 81 страница, `faults=0`. Запись выполнялась только в disposable QEMU snapshot overlay. Восстановление не публикуется по одному лишь кадру или host-событию: требуется гостевой маркер плюс QMP acceptance.

## Воспроизведение

Каждый профиль собирался через `python tools/host/build.py --platform-case blk-route <один из --blk-write-error-test, --blk-flush-error-test, --blk-write-timeout-test, --blk-flush-timeout-test> --blk-write-recovery-test --blk-request-count 1 --blk-request-lba 10 --blk-repeat-requests 1 --out TEMP/stage975-final-<profile>`; затем `python tools/host/qemu_acceptance.py --build TEMP/stage975-final-<profile> --timeout 90`.

Машинные отчёты и журналы: `TEMP/stage975-final-write-eio/`, `TEMP/stage975-final-flush-eio/`, `TEMP/stage975-final-write-timeout/`, `TEMP/stage975-final-flush-timeout/`; сводные журналы рядом имеют суффиксы `-build.log` и `-qemu.log`.

Образы: WRITE EIO `72ec67a9432f08b5dab8d5d67abd13412cb01e1b20e0cff74be73bacf0a60f70`; FLUSH EIO `8df007d682db453a9ed6a8f14733174378dbb9c99167e9efc24ec0b59bbc2aa4`; WRITE timeout `abf892b190067a4b3ee6824e47f8dba402a3f571574b2727cfb0049d363f43ff`; FLUSH timeout `8c7a9c76c917b4100f61ba45c0d525640c348a19eb8cec4823b4d38023090249`.

## Границы

Это одно устройство, один CPU и один сектор в test-only ATA PIO маршруте. Проверка не вводит публичный файловый write ABI и не доказывает durable commit, разрешение неоднозначного результата после перезапуска, reboot/power-loss recovery, конкурентных writers, физический носитель или полную K8/SMP-регрессию. SAFE-09 остаётся открытым.

Отдельная инъекция ошибки самого read-back не входила в эту матрицу; отказная ветка подтверждена несовпадающим содержимым после WRITE EIO, а три точных совпадения проверили FLUSH-only reconciliation.

Предэтапный Office Git backup: `c1a9629d1a65775c8a6cbf72d7e59475473038b9`.

## Файлы и объём изменений

Изменения ниже подсчитаны относительно предэтапного снимка `c1a9629d1a65775c8a6cbf72d7e59475473038b9`, а не относительно давно изменённой основной ветки.

| Файл | Назначение / изменение |
|---|---|
| `docs/stages/KERNEL_STAGE_975.md` | Создан этот отчёт; 65 строк. |
| `docs/reports/control-center/SAFE-09-BLK-WRITE-RECONCILIATION-975.md` | Создана краткая карточка результата для Control Center; 15 строк. |
| `src/drivers/platform_device.gsl` | +70 / −1 строка: volatile scratch, compare/read-back, FLUSH-only recovery; удалён временный debug-вывод. |
| `src/services/fs01_файловая_служба.gsl` | +1 / −1: подключение test recovery исхода. |
| `src/kernel/core/platform_acceptance.gsl` | +1 / −1: новый гостевой recovery outcome в приёмочном предикате. |
| `tools/host/build_impl.py` | +12 / −2: параметр и профили инъекции recovery. |
| `tools/host/qemu_acceptance.py` | +16 / −6: гостевые маркеры и QMP критерии четырёх профилей. |
| `tools/host/platform_check.py` | +33 / −28: ожидаемые результаты recovery-профилей. |
| `docs/architecture/BLOCK_DEVICE_CONTRACT.md` | +6 / −1: статус и границы reconciliation. |
| `docs/roadmap/KERNEL_CHECKLIST.md` | +2 / −1: запись этапа и состояние SAFE-09. |
| `docs/roadmap/KERNEL_ROADMAP.md` | +2 / −2: текущая и предыдущие проверенные точки. |
| `CHANGELOG.md` | +5 / −1: журнал этапа 975. |
| `work/control-center/offline-data.js` | Обновлена автономная копия Control Center; 1 строка, 13 643 865 байт. |

В каждом из четырёх `TEMP/stage975-final-<profile>/` созданы `build-report.json` (282 строки), `boot-report.json` (816–821 строка), `guseva-p0.img` (17 825 792 байта) и `BOOTX64.EFI` (1 879 552 байта). Для каждого профиля `TEMP/stage975-final-<profile>-build.log` содержит 282 строки; `-qemu.log` — 816–821 строку. Это локальные диагностические артефакты, не файлы исходников.
