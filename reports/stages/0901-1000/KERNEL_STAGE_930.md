# Этап 930 — SAFE-09: отказ по невыданному BLK-01 token

**Статус этапа: PASS — ограниченный UP/QEMU-профиль. SAFE-09 остаётся открыт.**

## Критерий

На действующем трёхкомпонентном BLK-01 маршруте service передаёт драйверу ненулевой shared-page token, не выданный ни клиенту, ни службе. Syscall 78 должен вернуть `IPC_STALE`; драйвер обязан вернуть отказ по IPC, клиент должен увидеть `FAILED`, ATA I/O не должно быть, временные отображения и ресурсы должны очиститься.

## Реализация

- Добавлен взаимоисключающий профиль `--blk-unissued-driver-token-test`; используется `UINT64_MAX` как явно невыданное значение.
- Клиент передаёт режим службе через BLK-01 IPC payload. Служба направляет `UINT64_MAX` драйверу, сохраняя обычный grant и mapping клиента.
- Гостевая приёмка требует `IPC_STALE`, отказной reply, `FAILED` и нулевой count.
- Host trace validator доказывает, что `UINT64_MAX` не встречался как результат syscall 77, был аргументом syscall 78 драйвера, а отказ получен до detach и передан обратно клиенту.

## Предэтапный snapshot

Office Git, `backup/stage-snapshots`: `d4fa00b568d795ec94b9605bf896ff26ead213f6`.

## Приёмка

Сборка:

```text
python tools/host/build.py --out TEMP/stage930-blk-unissued-token --platform-case blk-route --blk-request-count 1 --blk-request-lba 2 --blk-expect-reject --blk-unissued-driver-token-test
```

QEMU:

```text
python tools/host/qemu_acceptance.py --build TEMP/stage930-blk-unissued-token --timeout 30
```

Первая сборка выявила ошибку профиля: локальный GSL-флаг был объявлен повторно. Повторное объявление удалено; успешная сборка имеет `build_status=success`. QEMU 11.1.0, q35/TCG, один CPU, 128 MiB: PASS; гость остановился штатно. Образ SHA-256: `90a97055d448148bb1362aa66dcf1f337423015d423069f4f2880573278d8a03`.

`boot.log` подтверждает: service подключил client token 1; service выдал отдельный driver token 2; driver вызвал syscall 78 с `UINT64_MAX` и получил `18446744073709551593` (`IPC_STALE`); отказной IPC reply успешно доставлен; service отсоединил client mapping после отказа и ответил клиенту. `boot-report.json` host acceptance: `driver_token_refusal=IPC_STALE`, `UINT64_MAX was not granted and returned IPC_STALE`, 3/3 компонентов, faults=0. Гостевой маркер — `BLK_ROUTE_REJECT_PASS`, освобождено 56 страниц, ядро завершилось штатным halt.

QEMU block statistics: read=0 B, write operations=0, write bytes=0. SHA-256 fixture до/после совпадает: `4a6104adfcb0a033a312775179b2e5d8a8d599a3c1acf4e1e6cabdfcc370594f`.

## Границы

Принят только профиль с `UINT64_MAX`. Не проверены все возможные неизвестные значения, переполнение/поколения token, конкурентные изменения mapping, отказные буферы, timeout/cancel/owner-exit, физический накопитель, файловая система и полная K8-регрессия. Это не закрывает SAFE-09.

## Файлы

- Изменены: клиент GSL — 94 строки; служба — 104; `platform_acceptance.gsl` — 2785; `build_impl.py` — 889; `qemu_acceptance.py` — 6940; `platform_check.py` — 5199; контракт BLK-01 — 35.
- Созданы: `docs/stages/KERNEL_STAGE_930.md` — 30 строк; `docs/reports/control-center/SAFE-09-BLK-UNISSUED-TOKEN-930.md` — 9 строк.
- Обновлены: `CHANGELOG.md` — 4141 строка; `docs/roadmap/KERNEL_ROADMAP.md` — 246; `docs/roadmap/KERNEL_CHECKLIST.md` — 1030.
- QEMU-артефакты в `TEMP/stage930-blk-unissued-token`: 67 файлов, 42 874 771 байт (примерно 40,9 MiB).
