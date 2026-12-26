# Этап 973 — SAFE-09 / BLK-01: отмена после передачи WRITE/FLUSH

**Результат: ограниченная UP/QEMU-приёмка PASS. SAFE-09 остаётся открытым.** Этап объединяет disposition отмены, фактическое завершение WRITE/FLUSH и проверку read-back в одну сквозную приёмку.

## Критерий

Если BLK-запрос уже доставлен службе, отмена не должна маскировать завершённую запись или изображать остановку накопителя. Клиент получает `IPC_CANCEL_PENDING`, затем обрабатывает реальный ответ и проверяет записанные данные чтением. Запрос отмены должен применяться только к выбранной операции, не нарушая следующий read-back запрос.

## Изменения

- `src/services/fs01_файловая_служба.gsl`: объединённый сценарий отменяет первый write-запрос после отправки, принимает `IPC_CANCEL_PENDING`, сверяет сохранённый буфер и далее отдельно читает тот же сектор. Диагностические поля фиксируют ответ именно отменённого запроса, не затираясь последующим чтением.
- `src/kernel/core/platform_acceptance.gsl`: конечный предикат использует снимок результата буфера отменённой WRITE, проверяет фактическое завершение и очистку.
- `tools/host/build_impl.py`: добавлена допустимая комбинация cancel + тестовый WRITE/read-back для LBA 10/count 1/repeat 2; остальные смешанные профили по-прежнему отвергаются.
- `tools/host/qemu_acceptance.py`, `tools/host/platform_check.py`: подтверждают `IPC_CANCEL_PENDING`, успешный WRITE/FLUSH/read-back, QMP-счётчики и освобождение ресурсов.

## Приёмка

Сборка:

```text
python tools/host/build.py --out TEMP/stage973-cancel-write-r4 --platform-case blk-route --blk-request-count 1 --blk-request-lba 10 --blk-repeat-requests 2 --blk-request-cancel-test --blk-write-readback-test
```

QEMU:

```text
python tools/host/qemu_acceptance.py --build TEMP/stage973-cancel-write-r4 --timeout 90
```

Сборка и QEMU acceptance завершились успешно; exit code QEMU acceptance = 0. Артефакты: `TEMP/stage973-cancel-write-r4/boot-report.json`, `qemu-acceptance.log`, `boot.log`, `build-report.json`, `screen.png`.

- Гость: syscall 53 вернул `18446744073709551587` (`IPC_CANCEL_PENDING`); `BLK-01 cancel final predicate=1`.
- Первый write-запрос завершился фактическим `COMPLETED/status=5,count=1`; затем read-back второго запроса сравнил весь сектор (64 qword). Маркер: `BLK_ROUTE_WRITE_READBACK_PASS`.
- QMP: 1 запись/512 Б и 1 чтение/512 Б; failed writes/flushes/reads = 0.
- Базовый fixture SHA-256 до/после `4a6104adfcb0a033a312775179b2e5d8a8d599a3c1acf4e1e6cabdfcc370594f`; запись была в изолированный QEMU overlay.
- Четыре CPL3-компонента, 86 страниц возвращено, faults=0; гость дошёл до `KERNEL: halt`.
- Образ SHA-256: `bd577caf9526ea3070c702422708751b49ac4cc52b9c8897e0b5e057f8f7db54`.

Предэтапный Office Git backup: `8f2da5851dc54cd05403d89c6a2f24057a8f35ea`.

## Границы

Это test-only write/read-back маршрут через disposable overlay, не публичный файловый write ABI. Результат **не** доказывает прекращение или откат уже принятой ATA-команды, долговечность на физическом накопителе, crash/power-loss recovery, конкурентную запись или полную K8-регрессию. SAFE-09 остаётся открытым.
\n## Повторная READ-cancel регрессия\n\nПосле изменений этапа 973 пересобран профиль отмены READ из этапа 972. QEMU acceptance PASS: 1 чтение/512 Б, 0 записей, базовый fixture неизменён; 4 CPL3-компонента, 80 страниц возвращено, faults=0. Образ SHA-256 `8a28db301146dc025c467be766c22d1209601faca00d9d8827e628c989f22dfe`; артефакты `TEMP/stage973-cancel-read-regression/`.\n