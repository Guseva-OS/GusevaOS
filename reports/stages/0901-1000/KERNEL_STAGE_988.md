# Этап 988 — SAFE-09 / FS-01: идемпотентность redo recovery после home-sector

**Статус: PASS (ограниченная UP/QEMU-приёмка).** После подтверждённых home-sector WRITE+FLUSH гость был сброшен до очистки redo COMMIT; вторая загрузка нашла журнал, повторно проверила/применила запись, очистила COMMIT и завершила работу.

## Проверенный сценарий

`CPL3 FS client → CPL3 FS-01 → CPL3 BLK-01 → CPL3 ATA driver → QEMU block backend`

Первая загрузка остановлена тестовой точкой после home-sector FLUSH и до очистки COMMIT. QMP выполнил один `system_reset`. При второй загрузке FS-01 обнаружила COMMIT и descriptor, replay-нула payload в home-sector, сверила read-back и очистила COMMIT. Гостевой маркер: `FS01_PUBLIC_WRITE_RECOVERY_PASS`.

## Дефекты host acceptance, исправленные в ходе этапа

- Проверка платформы ожидала прежний текст маркера сбоя до home-sector, поэтому отвергала корректный after-home сценарий. Ожидаемый маркер теперь выбирается по профилю.
- Двухзагрузочный цикл считал первый `KERNEL: halt` достаточным после появления recovery-маркера. Ожидание теперь требует `KERNEL: ready` и `KERNEL: halt` от обеих загрузок до проверки QMP.
- Текстовые сведения QMP в отчёте приведены к фактическому счёту after-home профиля.

## Приёмка

- Команда сборки: `python tools/host/build.py --platform-case blk-route --blk-fixture-sectors 66581 --blk-request-count 1 --blk-request-lba 0 --blk-repeat-requests 4 --blk-fs-multicluster --blk-fs-handle-matrix --blk-fs-public-write-recovery-test --blk-fs-public-write-crash-after-home --out TEMP/stage988-fs-recovery-after-home` — PASS.
- QEMU: `python tools/host/qemu_acceptance.py --build TEMP/stage988-fs-recovery-after-home --guest-restarts 1 --timeout 90` — PASS; QEMU 11.1 q35/TCG, UP/128 MiB, один reset; оба boot завершились `KERNEL: halt`.
- 4 CPL3-компонента, 152 страницы возвращено, faults=0.
- QMP: 18 reads / 9216 Б, 6 writes / 3072 Б, 6 FLUSH; failed I/O = 0.
- SHA-256 образа: `26e93f213a86af96b9846ae3ed334b562655bdde9cd3eef02d63599770327b1f`.
- Fixture SHA-256 до/после совпал: `a7990f7a25e74754cc139dd830e6403c276b231caeebd3758470e999cc565916`; QEMU использовал snapshot overlay.
- Машинный отчёт: `TEMP/stage988-fs-recovery-after-home/boot-report.json`; UART: `TEMP/stage988-fs-recovery-after-home/boot.log`.

## Snapshot и изменённые материалы

- Предэтапный Office Git snapshot: `e10c3bbbbd49ed439eac29e733ec090b0829c66` (`office/backup/stage-snapshots`).
- Runtime fault point after-home был добавлен в код сервиса FS-01 и тестовый профиль; хостовые acceptance-проверки/отчёт исправлены в `tools/host/platform_check.py` и `tools/host/qemu_acceptance.py`.
- Обновлены stage report, Control Center report, `CHANGELOG.md`, `docs/roadmap/KERNEL_CHECKLIST.md` и `docs/roadmap/KERNEL_ROADMAP.md`.

## Границы результата

Подтверждена одна секторная транзакция в QEMU snapshot overlay после тёплого QMP reset. Это не доказывает внезапное отключение питания, холодный запуск на физическом накопителе, параллельные/конкурентные записи, универсальную файловую систему или полную K8-регрессию. SAFE-09 остаётся открытым; карточка остаётся в работе.
