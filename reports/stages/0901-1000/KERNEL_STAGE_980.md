# Этап 980 — SAFE-09 / FS-01: отказ по повреждённому redo commit после reset

**Результат: PASS для ограниченного UP/QEMU-профиля. SAFE-09 остаётся открыт.**

Перед началом этапа создан Office Git snapshot `6464de06b23d9594c6bad1a08b0e5357c7c33882` в `backup/stage-snapshots`.

## Что реализовано

Добавлен отдельный test-only режим `--blk-redo-corrupt-commit-test`. CPL3 файловая служба записывает payload и descriptor на тестовые LBA 11/12, затем записывает commit на LBA 13 с намеренно неправильной контрольной суммой. После одного QMP `system_reset` та же QEMU snapshot overlay предъявляет этот commit гостю повторно. FS-01 возвращает запросу состояние FAILED/status=6/count=0/error=32; повреждённая транзакция не публикуется как успешная.

Приёмщик связывает guest-маркеры и отказной статус с QMP агрегатами. QMP подтвердил 2 чтения LBA 13 (по одному до и после reset), 3 записи/1536 Б и 3 FLUSH — только до reset. После reset новых записей не было. Failed reads/writes/FLUSH — 0; исходный fixture остался неизменным, SHA-256 `4a6104adfcb0a033a312775179b2e5d8a8d599a3c1acf4e1e6cabdfcc370594f`.

## Проверка

Свежая сборка и headless QEMU 11.1, q35/TCG, UP/1 CPU, 128 MiB, один reset:

- `python tools/host/build.py --platform-case blk-route --platform-count 4 --blk-request-lba 10 --blk-request-count 1 --blk-repeat-requests 7 --blk-redo-corrupt-commit-test --out TEMP/stage980-redo-corrupt-final4` — build success.
- `python tools/host/qemu_acceptance.py --build TEMP/stage980-redo-corrupt-final4 --guest-restarts 1 --timeout 90` — PASS.
- Образ SHA-256: `39deba731f2a36eb0218fd4780ced578da5cc329731b98d5e8767f1bb134c8a3`.

Гость вернул ожидаемый отказ и QMP-счётчики соответствуют сценарию. Второй guest boot не дошёл до `KERNEL: halt`; QEMU остался запущен на момент фиксации ожидаемого отказа. Поэтому этап подтверждает fail-closed ответ и отсутствие записей после reset, но **не** штатное завершение ОС после этого отказа.

## Границы и следующий блок

Проверен один вид повреждения: неправильный checksum commit. Тёплый `system_reset` в disposable QEMU overlay не доказывает cold boot, отключение питания, физическую долговечность, восстановление после каждой границы redo или готовность публичного write ABI. SAFE-09 остаётся частичным.

Следующий функциональный блок — одна укрупнённая кампания с reset/fault на границах payload, descriptor, commit, home-sector и очистки commit, плюс проверки отказа до публикации данных. Не делать отдельные этапы для каждого поля одного дескриптора.

## Изменённые исходники и документация

Числа изменений даны относительно предэтапного Office snapshot `6464de06...`; число строк — в текущих файлах.

| Файл | Назначение | Добавлено / удалено | Строк |
|---|---|---:|---:|
| `tools/host/build_impl.py` | режим сборки и проверка параметров | +15 / −9 | 1133 |
| `tools/host/qemu_acceptance.py` | reset, маркеры, QMP-счётчики и ожидаемый отказ | +36 / −19 | 7876 |
| `tools/host/platform_check.py` | связь guest-отказа с приёмкой маршрута | +7 / −3 | 5983 |
| `src/services/fs01_файловая_служба.gsl` | test-only повреждённый commit и обработка recovery | +10 / −10 | 539 |
| `src/kernel/core/platform_acceptance.gsl` | проверка отказного статуса | +4 / −3 | 2864 |
| `docs/architecture/FILE_SERVICE_CONTRACT.md` | границы доказательства этапа 980 | +1 / −1 | 104 |
| `docs/roadmap/KERNEL_ROADMAP.md` | результат и следующий укрупнённый блок | +2 / −2 | 761 |
| `docs/roadmap/KERNEL_CHECKLIST.md` | запись этапа без закрытия SAFE-09 | +1 / 0 | 2319 |
| `CHANGELOG.md` | хронологическая запись PASS и ограничений | +6 / 0 | 12829 |

Созданы два постоянных отчёта: `docs/stages/KERNEL_STAGE_980.md` и `docs/reports/control-center/SAFE-09-FS01-REDO-FAULTS-980.md`. Полный перечень файлов сборки с назначением, размером и числом строк/байт — `TEMP/stage980-redo-corrupt-final4/artifact-inventory.csv`.

## Артефакты

| Путь | Назначение | Строк / байт |
|---|---|---:|
| `TEMP/stage980-redo-corrupt-final4/boot-report.json` | итоговый QEMU/QMP отчёт, `result=PASS` | 1612 строк |
| `TEMP/stage980-redo-corrupt-final4/boot.log` | UART журнал двух гостевых запусков | 1252 строки |
| `TEMP/stage980-redo-corrupt-final4/build-report.json` | параметры и fingerprint сборки | 286 строк |
| `TEMP/stage980-redo-corrupt-final4/guseva-p0.img` | тестовый boot/ATA образ | 17 825 792 байта |
| `TEMP/stage980-redo-corrupt-final4/BOOTX64.EFI` | EFI бинарный образ | 1 890 304 байта |
| `TEMP/stage980-redo-corrupt-final4/artifact-inventory.csv` | полный инвентарь файлов каталога сборки | см. число строк в CRM-отчёте |
