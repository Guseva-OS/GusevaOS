# Этап 996 — SAFE-09 / FS-01: сгруппированная open-child fail-closed матрица

**Статус: PASS в ограниченном UP/QEMU профиле. SAFE-09 остаётся открытым.**

## Результат

В одном гостевом запуске FS-01 получил от CPL3-клиента canonical 8.3 имя отсутствующего файла через read-only shared-page grant. Служба вернула `IPC_DENIED`, не запустила чтение файла и инвалидировала временное состояние объекта. В той же гостевой приёмке проверены:

- отдельный валидатор отклонил 8.3 traversal-имя (`..`, результат 3);
- общий предикат маршрута open отклонил forged volume handle (`0`, то есть запрос не разрешён);
- повторный attach уже отсоединённого grant вернул `IPC_STALE`;
- IPC detach прошёл (`0`), попытка отозвать уже отсоединённый токен вернула `IPC_STALE`, а клиент успешно снял mapping и освободил резерв (`0/0`);
- после запроса открытия не было отправлено продолжение READ; служба завершилась без ошибки.

Отказ traversal-имени и forged-volume проверены через вызываемые тем же гостевым сервисом валидатор и общий open-gate predicate; они не являются тремя отдельными входящими IPC-запросами. Реальный IPC open-запрос в этой кампании — canonical отсутствующее имя.

## Проверка

- `python -m py_compile tools/host/build_impl.py tools/host/platform_check.py tools/host/qemu_acceptance.py` — PASS.
- Сборка профиля `blk-route`, 4 компонента, FAT32 multicluster + open-child negative matrix — BUILD PASS.
- QEMU 11.1.0, q35/TCG, UP/128 MiB — PASS; CPU halt подтверждён.
- Гостевой маркер: `FS01_OPEN_CHILD_NEGATIVE_PASS`.
- IPC: имя отклонено `IPC_DENIED` (`18446744073709551599`); attach старого grant — `IPC_STALE` (`18446744073709551593`); reply syscall `0`; detach `0`; unmap/release `0/0`; faults `0`; возвращено 108 страниц.
- QMP: 6 чтений секторов / 3072 Б (единица счётчика — сектор 512 Б), 0 записей, 0 FLUSH; fixture SHA-256 до/после совпал: `a7990f7a25e74754cc139dd830e6403c276b231caeebd3758470e999cc565916`.
- SHA-256 boot image: `a6f70d8fe0ec363979699b8cb9e518389895422250e3fd1b3bcaf8a82563062b`; EFI файл 1,970,176 Б; полный disk image 17,825,792 Б.

## Границы

Это один UP/QEMU fixture и ограниченный read-only open-child путь. Не проверены отдельные IPC open-запросы для каждого отрицательного варианта, произвольные каталоги и вложенные пути, TOCTOU, конкурентные клиенты, supervisor restart/revalidation, физический накопитель и полная K8-регрессия. Этап не закрывает FS-01 или SAFE-09.

## Артефакты и изменения

- `TEMP/stage996-open-child-negative/boot-report.json`
- `TEMP/stage996-open-child-negative/boot.log`
- `TEMP/stage996-open-child-negative/build-report.json`
- `work/stage996-qemu.log`
- Изменены: `src/services/fs01_файловая_служба.gsl`, `src/kernel/core/platform_acceptance.gsl`, `tools/host/build_impl.py`, `tools/host/platform_check.py`.
- Добавлены отчёты: `docs/stages/KERNEL_STAGE_996.md`, `docs/reports/control-center/SAFE-09-FS01-OPEN-CHILD-NEGATIVE-996.md`.
- Pre-stage Office Git snapshot: `6005a3b30bc25ff82e80e3aa7423a5a83519a5c5`.

Следующий укрупнённый шаг — одна кампания supervisor-controlled recovery/revalidation после fail-closed с новым поколением handle и проверкой живого CPL3-соседа. SAFE-09 остаётся в работе.
