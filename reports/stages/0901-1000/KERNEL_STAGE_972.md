# Этап 972 — SAFE-09 / BLK-01: disposition отмены до и после доставки

**Результат: ограниченная UP/QEMU-приёмка PASS. SAFE-09 остаётся открытым.** Связанные исходы отмены собраны в один этап и один гостевой профиль; отдельные номера на варианты до/после доставки не вводились.

## Критерий

Системный вызов отмены не должен выдавать уже доставленную запросу операции за остановленную. Запрос до доставки можно отменить немедленно. После доставки вызывающая сторона получает отдельное состояние «отмена ожидает», а затем — фактический результат операции. Буфер и ресурсные полномочия должны быть очищены по завершении.

## Изменения

- `src/kernel/core/ipc_abi.gsl`: добавлен результат `IPC_CANCEL_PENDING` (`u64 -29`).
- `src/kernel/core/platform_core.gsl`: syscall 53 немедленно отменяет запрос в очереди; для доставленного отменяемого запроса отмечает просьбу об отмене и возвращает `IPC_CANCEL_PENDING`, не заявляя, что ATA-команда остановлена или её побочные эффекты откачены.
- `src/services/fs01_файловая_служба.gsl`: гостевой профиль принимает queued-cancel либо pending-cancel с последующей проверкой реального статуса, счётчика и данных чтения.
- `src/kernel/core/platform_acceptance.gsl`: добавлены отдельные предикаты обоих исходов, проверка фактического завершения и очистки отображений/буфера.
- `tools/host/platform_check.py`, `tools/host/qemu_acceptance.py`: проверяют финальный guest marker, профиль QEMU/QMP, ресурсы и отсутствие записи в носитель.
- `tools/host/build_impl.py`: описание `--blk-request-cancel-test` уточнено для исхода до или после доставки.

## Приёмка

Сборка:

```text
python tools/host/build.py --out TEMP/stage972-cancel-contract-release2 --platform-case blk-route --blk-request-count 1 --blk-request-lba 2 --blk-expect-reject --blk-request-cancel-test
```

QEMU:

```text
python tools/host/qemu_acceptance.py --build TEMP/stage972-cancel-contract-release2 --timeout 90
```

QEMU acceptance завершилась с кодом 0. Артефакты: `TEMP/stage972-cancel-contract-release2/boot-report.json`, `qemu-acceptance.log`, `boot.log`, `build-report.json`, `screen.png`.

- Гость сообщил `BLK-01 cancel final predicate=1` и остановился на `KERNEL: halt`.
- Фактический timing: запрос уже был доставлен; syscall отмены вернул `18446744073709551587` (`IPC_CANCEL_PENDING`), pending predicate=1, queued predicate=0.
- Операция не была объявлена остановленной: клиент получил `status=5` (`COMPLETED`), `count=1`; содержимое сектора LBA 2 проверено, исходный буфер изменился ожидаемыми данными.
- QMP: 1 чтение / 512 Б, 0 записей; SHA-256 исходного fixture до и после `4a6104adfcb0a033a312775179b2e5d8a8d599a3c1acf4e1e6cabdfcc370594f`.
- Гостевая приёмка: 4 CPL3-компонента, 80 страниц возвращено, 0 faults; итоговый предикат очистки подтвердил detach/unmap/release.
- Образ SHA-256: `f6adbb38fc6794a0646753a9bf97975158bfd8e195dff44b37096aac0c62bccb`.

Предэтапный резерв Office Git: `134914db59ac2de432017a1bbd8d752ea09f3082`.

## Границы

Профиль подтверждает передачу запроса по IPC, смысл результата отмены и клиентскую обработку фактического завершения на одном CPU в QEMU. Он **не** доказывает остановку уже выполняемой ATA-команды, отмену или откат её записи, crash/power-loss recovery, долговечность, поведение физического диска, SMP или полную K8-регрессию. SAFE-09 остаётся открытым.
