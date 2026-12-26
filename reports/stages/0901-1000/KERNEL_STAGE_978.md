# Этап 978 — SAFE-09 / FS-01: сохранение сектора между гостевыми перезапусками

**Результат: PASS для ограниченного QEMU persistence-профиля. SAFE-09 и redo-recovery остаются открытыми.** Этап завершает инфраструктуру QMP guest restart этапа 978 и проверяет, что запись из гостевого CPL3-маршрута читается после повторной загрузки в том же QEMU overlay.

## Что сделано

- Добавлен `--blk-write-persistence-test`: файловая служба сначала читает LBA 10. Если сектор чистый, она записывает шаблон и подтверждает операцию через CPL3 BLK/ATA путь; если данные уже присутствуют, повторно читает и сравнивает сектор, не выдавая вторую запись.
- QEMU-приёмка удерживает один snapshot overlay, выполняет `system_reset` между загрузками и требует оба гостевых маркера: `BLK_ROUTE_PERSISTENCE_SEED_PASS` и `BLK_ROUTE_PERSISTENCE_REBOOT_PASS`.
- Проверка результата сопоставляет гостевые маркеры с QMP block statistics и ожидает неизменность исходного fixture. Запись остаётся только во временном QEMU overlay.

## Приёмка

Свежая сборка:

```powershell
python tools/host/build.py --platform-case blk-route --blk-request-count 1 --blk-request-lba 10 --blk-repeat-requests 2 --blk-write-persistence-test --out TEMP/stage978-write-persistence
```

Свежая QEMU-приёмка:

```powershell
python tools/host/qemu_acceptance.py --build TEMP/stage978-write-persistence --timeout 40 --guest-restarts 1
```

Результат: QEMU 11.1 / q35 / TCG, один CPU, 128 MiB; один успешный QMP `system_reset`; оба гостевых маркера и два `KERNEL: halt`. QMP: 2 чтения / 1024 Б, 1 запись / 512 Б, 1 FLUSH, 0 failed read/write/flush. Fixture SHA-256 до/после совпал: `4a6104adfcb0a033a312775179b2e5d8a8d599a3c1acf4e1e6cabdfcc370594f`. Отчёт сообщил 4 компонента, 4 запуска, 88 возвращённых страниц и 0 faults. Образ SHA-256: `e1d97b7487ae55b4992f416c8a87c249d90310650c1dbd8ad0bac3f4a0d324b1`.

Отчёт машины: boot-report.json (материал в рабочем архиве); гостевой журнал: boot.log (материал в рабочем архиве).

## Границы

Профиль подтверждает только сохранение тестового сектора в одном QEMU snapshot overlay через тёплый `system_reset`. Он не реализует и не подтверждает redo-журнал, commit-запись, восстановление незавершённой транзакции, публичную файловую запись, cold boot/power-loss, долговечность физического накопителя, multi-sector atomicity или полную K8/SMP-регрессию. Следующая функциональная работа — единая реализация redo commit/recovery и сгруппированная приёмка с перезапуском на границах протокола, описанных в `FILE_SERVICE_CONTRACT.md`.

Предэтапный Office Git snapshot для этапа 978: `9ebbc885ed9e3d32d1fc5c40b0609d66e92e700a`.
