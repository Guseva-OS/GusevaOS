# Этап 979 — SAFE-09 / FS-01: одно-секторный redo commit и replay

**Результат: PASS в ограниченном test-only UP/QEMU-профиле. SAFE-09 открыт.**

Перед началом создан и отправлен Office Git snapshot `ed45765a8d020c92162438472a1b6980c91a1803`.

## Изменение

Добавлен отдельный `--blk-redo-recovery-test` поверх уже работающего CPL3 file-service → BLK service → ATA driver маршрута. Тест использует зарезервированные fixture LBA: payload=11, descriptor=12, commit=13, home=10. Descriptor и commit включают версию, generation, целевой/redo LBA и контрольные суммы. Все записи проходят существующий WRITE+FLUSH путь драйвера.

## Групповой сценарий

1. Загрузка 1 читает пустой commit; затем записывает payload, descriptor, commit.
2. QEMU выполняет один QMP `system_reset`, сохраняя тот же временный overlay.
3. Загрузка 2 проверяет commit, descriptor и весь payload; воспроизводит home sector; проверяет read-back; очищает commit и проверяет очистку.

Свежая сборка и headless QEMU 11.1/q35/TCG/128 MiB/1 CPU — PASS. Один reset; seed/recovery маркеры и два halt присутствуют. QMP: 6 reads/3072 B, 5 writes/2560 B, 5 FLUSH, failed I/O=0; 4 CPL3 компонента, 100 страниц возвращено, faults=0. Fixture hash до/после одинаков (`4a6104adfcb0a033a312775179b2e5d8a8d599a3c1acf4e1e6cabdfcc370594f`). Image SHA-256 `669edf1afb08d2dda38aa1dd5b8a01f7f726d44989f0d3395f3e4b632cdb8912`.

## Границы

QMP считает агрегированные I/O операции, а LBA/содержимое проверяет сам гостевой тест. Проверен только чистый путь и тёплый reset в snapshot overlay. Не проверены reset/crash на каждой границе, повреждённый журнал, I/O отказ внутри commit/replay, cold boot/power loss, физический диск/кэш, параллельные writers, произвольные транзакции и public file-write ABI. Поэтому это не завершение FS-01 и не заявление о физической долговечности. SAFE-09 остаётся частичным.

## Файлы и число строк

- `TEMP/stage979-redo/boot-report.json` — машинный отчёт QEMU/QMP, 2306 строк.
- `TEMP/stage979-redo/boot.log` — UART журнал обеих загрузок, 1906 строк.
- `TEMP/stage979-build-final.log` — build output, 285 строк.
- `TEMP/stage979-qemu-final.log` — QEMU acceptance output, 2306 строк.
- Этап 979 (материал в рабочем архиве) и постоянная запись Control Center (материал в рабочем архиве).

Изменённые файлы исходников и документации:
| Файл | Назначение | Строк |
|---|---|---:|
| `tools/host/build_impl.py` | параметр сборки и проверка тестового профиля | 1127 |
| `tools/host/qemu_acceptance.py` | QMP reset, маркеры фаз гостя и проверка агрегатов | 7859 |
| `tools/host/platform_check.py` | приёмка маршрута, результата и очистки ресурсов | 5979 |
| `src/services/fs01_файловая_служба.gsl` | test-only запись redo и проверка replay в CPL3 файловой службе | 539 |
| `src/kernel/core/platform_acceptance.gsl` | маркеры приёмки фаз seed и recovery | 2863 |
| `docs/architecture/FILE_SERVICE_CONTRACT.md` | границы подтверждения | 104 |
| `docs/roadmap/KERNEL_ROADMAP.md` | актуальный результат и укрупнённый следующий блок | 761 |
| `docs/roadmap/KERNEL_CHECKLIST.md` | SAFE-09 остаётся частичным; этап 979 внесён | 2318 |
| `CHANGELOG.md` | сводка этапа в CHANGELOG | 12823 |


| `docs/stages/KERNEL_STAGE_979.md` | отчёт этапа | 46 |
| `docs/reports/control-center/SAFE-09-FS01-REDO-RECOVERY-979.md` | запись Control Center | 50 |
