# Этап 932 — SAFE-09: отказ нулевого BLK shared-page token

**Статус этапа: PASS — один ограниченный UP/QEMU-профиль. SAFE-09 остаётся открыт.**

## Критерий

В существующем маршруте BLK-01 служба передаёт отдельному CPL3-драйверу нулевой shared-page token. Syscall 78 драйвера должен вернуть `IPC_STALE`; отказ должен вернуться через IPC к клиенту, служба должна снять своё отображение, ATA I/O не должно начаться, а все три компонента должны завершиться без fault.

## Реализация

Добавлен профиль `--blk-zero-driver-token-test` и его передача от сборки через CPL3-клиент и службу к тестовой конфигурации ядра. Исправлен предикат host-трассировки в `platform_runtime.gsl`: прежняя вложенность условий фактически скрывала syscall 77–80. Это диагностическое исправление; политика syscall не менялась. Благодаря исправлению гостевая трасса теперь подтверждает фактический вызов syscall 78 с нулевым аргументом, а не только итоговые поля состояния.

## Предэтапный snapshot

Office Git, branch `backup/stage-snapshots`: `3b61485f2927b2a352f3735be9911967a661cc94` (`932 — SAFE-09: отказ нулевого BLK shared-page token`).

## Приёмка

Сборка:

```text
python tools/host/build.py --out TEMP/stage932-blk-zero-token --platform-case blk-route --blk-zero-driver-token-test --blk-request-count 1 --blk-request-lba 2 --blk-expect-reject
```

QEMU:

```text
python tools/host/qemu_acceptance.py --build TEMP/stage932-blk-zero-token --timeout 30
```

Обе команды завершились с кодом 0. QEMU 11.1, q35/TCG, UP, 128 MiB, UEFI; `result=PASS`, `cpu_halted=true`. Итоговый образ SHA-256: `d058cb8f8a5885d7a44bcde0d3d3e28881bfd174c0089cd61a83a2b39787b73d`.

`boot.log` подтверждает маршрут и результат вызовов:

- Роли: клиент slot 0 / ID 65537, служба slot 1 / ID 65538, драйвер slot 2 / ID 65539.
- Syscall 78 службы с выданным token `1` создал отображение; syscall 77 выдал драйверу отдельный token `2`.
- Syscall 78 драйвера, owner `65539`, получил arg1 `0` и вернул `18446744073709551593` (`IPC_STALE`, unsigned `-23`).
- Драйвер отправил отказ; служба выполнила syscall 80 и получила `0` при снятии отображения. Клиент получил отказной ответ; гостевой маркер — `BLK_ROUTE_REJECT_PASS`.
- В QEMU: ATA sectors read `0`, block read bytes `0`, write operations/bytes `0`; SHA-256 fixture до и после совпадает: `4a6104adfcb0a033a312775179b2e5d8a8d599a3c1acf4e1e6cabdfcc370594f`.
- Создано и завершено 3 компонента, `faults=0`, освобождено 56 страниц, ядро штатно остановилось.

## Границы

Это один профиль отказа для нулевого токена в UP/QEMU. Этап не закрывает SAFE-09 и не подтверждает полный набор malformed/forged token, отказные буферы, timeout/cancel/owner-exit, полноценную файловую службу, физический накопитель, TOCTOU, атомарное восстановление или общую K8-регрессию.

## Файлы и число строк

Созданы:

- `docs/stages/KERNEL_STAGE_932.md` — 62 строки.
- `docs/reports/control-center/SAFE-09-BLK-ZERO-TOKEN-932.md` — 9 строк.

Изменены:

- `src/kernel/core/platform_runtime.gsl` — 6408 строк; исправлен предикат наблюдаемости syscall 77–80.
- `src/kernel/core/platform_acceptance.gsl` — 2814 строк; ожидаемый результат нулевого токена.
- `src/apps/blk01_клиент_маршрута.gsl` — 95 строк; передача профиля.
- `src/services/blk01_служба_блоков.gsl` — 106 строк; отправка нулевого токена драйверу.
- `tools/host/build_impl.py` — 917 строк; параметр и профиль сборки.
- `tools/host/platform_check.py` — 5351 строка; проверка трассы syscall 78 и отказа.
- `tools/host/qemu_acceptance.py` — 7031 строка; отражение результата профиля.
- `CHANGELOG.md` — 6093 строки; `docs/roadmap/KERNEL_ROADMAP.md` — 353 строки; `docs/roadmap/KERNEL_CHECKLIST.md` — 1114 строк.
