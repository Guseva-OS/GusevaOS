# Этап 990 — SAFE-09 / FS-01: групповая матрица аварийных границ redo

**Статус: ограниченный UP/QEMU PASS.** Единая кампания проверила три точки аварийного завершения публичной одно-секторной записи: после payload+descriptor до COMMIT, после COMMIT до home-sector и после home-sector WRITE+FLUSH до очистки COMMIT. Для каждой точки QEMU был полностью перезапущен отдельным процессом; сохранялся только file-backed COW overlay, а не RAM гостя.

## Результаты кампании

| Профиль | Гостевой результат после перезапуска | QMP суммарно по двум запускам | SHA-256 образа |
| --- | --- | --- | --- |
| До COMMIT | `FS01_PUBLIC_WRITE_ABORT_PASS`: orphan payload/descriptor распознаны, replay и повторная запись пропущены, клиент завершил read path; затем `KERNEL: halt` | 18 чтений / 9216 Б; 2 записи / 1024 Б; 2 FLUSH; ошибок I/O 0 | `4306869caea2f1070f0343a648ca08bb9eed5491fcb546f1d718e67c34a37abc` |
| После COMMIT, до home-sector | `FS01_PUBLIC_WRITE_RECOVERY_PASS`: COMMIT проверен, payload replay-нут, home-sector проверен, COMMIT очищен; затем `KERNEL: halt` | 18 чтений / 9216 Б; 5 записей / 2560 Б; 5 FLUSH; ошибок I/O 0 | `7fc9478431a5eb4e76c8797814a15f780a23e0de0be9a030999382d5b4fd0e08` |
| После home-sector FLUSH, до очистки COMMIT | Тот же recovery-маркер: повторный replay проверил home-sector, очистил COMMIT; затем `KERNEL: halt` | 18 чтений / 9216 Б; 6 записей / 3072 Б; 6 FLUSH; ошибок I/O 0 | `9c2f3873c33d465a832a28625f1953e5ee3502716a240a93b2809300eaba1a70` |

Во всех трёх профилях QEMU завершился с кодом 0, был подтверждён один полный перезапуск гостя, а SHA-256 исходного FAT32 fixture остался `a7990f7a25e74754cc139dd830e6403c276b231caeebd3758470e999cc565916`. Три результата сведены в `TEMP/stage990-fs-recovery-boundaries/campaign-report.json`; подробные UART/QMP логи лежат рядом.

## Что подтверждено

- До durable COMMIT обнаруженный orphan redo не применяется и не вызывает дублирующую публичную запись.
- После durable COMMIT восстановление применяет redo, проверяет целевой сектор и приводит журнал к согласованному состоянию.
- Если home-sector уже прошёл WRITE+FLUSH, повторное восстановление идемпотентно: сектор проверяется, COMMIT очищается.
- Host acceptance сверяет фазовый гостевой маркер, второй boot и halt, QMP I/O счётчики, ошибки I/O и неизменность исходного fixture.
- QEMU использует отдельный file-backed COW overlay и полный процессный перезапуск; `system_reset` с сохранённой RAM не используется как доказательство crash recovery.

## Изменённые исходники и отчётность

- `src/services/fs01_файловая_служба.gsl` — распознавание orphan redo до COMMIT и безопасное завершение клиентского пути.
- `src/apps/fs01_клиент_запроса.gsl` — не повторять write после обнаружения незавершённой pre-COMMIT транзакции.
- `src/kernel/core/platform_acceptance.gsl` — проверки трёх recovery-результатов в госте.
- `tools/host/build_impl.py` — конфигурация crash-boundary профиля.
- `tools/host/platform_check.py` — проверка ожидаемого orphan-redo результата и его маркера.
- `tools/host/qemu_acceptance.py` — поддержка file-backed overlay, процессного перезапуска и агрегированных QMP счётчиков.
- `tools/host/fs_public_write_recovery_campaign.py` — запуск объединённой трёхпрофильной кампании.
- Отчёт Control Center (материал в рабочем архиве).

## Границы

Это UP/QEMU-проверка одной тестовой транзакции на эмулируемом ATA PIO устройстве. COW overlay подтверждает восстановление между процессными перезапусками QEMU, но не реальное отключение питания, физическую долговечность накопителя или поведение его аппаратного кэша. Не проверялись конкурирующие писатели, физический носитель и полная K8-регрессия. SAFE-09 и FS-01 остаются открытыми.

## Резерв перед этапом

Office Git snapshot: `d98826c2f7fd4035da20831cddec7b7ae54ba8c7` (`office/backup/stage-snapshots`).
