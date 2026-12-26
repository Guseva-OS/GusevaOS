# Этап 1020 — SAFE-09 / FS-01: kernel-enforced file-object capability

**Результат: ограниченный UP/QEMU PASS; этап принят в указанном объёме. Карточка SAFE-09-905 и родительский SAFE-09 остаются «В работе».**

## Что сделано

Файловый handle переведён с одного только внутреннего идентификатора объекта на kernel-enforced capability с привязкой к владельцу, службе, правам, поколению и ID объекта. Ядро выдаёт capability только по действующему IPC ticket, проверяя фактического отправителя из записи IPC; поля отправителя, поданные приложением, не являются источником доверия. FS-01 возвращает клиенту выданный handle, при READ разрешает его через syscall 102, при CLOSE отзывает syscall 103. После закрытия повторное разрешение старого handle должно дать `IPC_STALE`.

Размер записи capability увеличен с 48 до 56 байт для сохранения object ID; смещены последующие таблицы platform state. Добавлены системное полномочие `file_object` (бит 8192) для FS-01 и syscall 101/102/103: issue/resolve/close. Существующие полномочия FS-01 сохранены; для этого профиля mask равна 8323. Host acceptance остаётся ограниченной выбранным профилем.

## Приёмка

- Сборка: `python tools/host/build.py --out TEMP/stage1020-file-cap-final --platform-case blk-route --blk-fixture-sectors 66581 --blk-request-lba 0 --blk-request-count 1 --blk-repeat-requests 4 --blk-fs-multicluster --blk-fs-open-path-test --blk-fs-toctou-substitution` — PASS.
- QEMU: `python tools/host/qemu_acceptance.py --build TEMP/stage1020-file-cap-final --timeout 120` — PASS; QEMU 11.1.0, q35/TCG, UEFI, 128 MiB, 1 CPU; `cpu_halted=true`.
- Гость завершил маршрут `CPL3 file client → CPL3 FS-01 → CPL3 BLK-01 → CPL3 ATA driver`; marker `FS01_OPEN_TOCTOU_PINNED_PASS`; 4 компонента, 172 страницы возвращены, faults=0.
- Гостевая трасса syscall: 101 выдал handle `131074`; 102 вернул закреплённый object ID `4295032837`; 103 закрыл handle с результатом 0; повторный 102 вернул `IPC_STALE` (`18446744073709551593`).
- QMP: 12 чтений/6144 Б, 1 запись каталога/512 Б и 1 FLUSH; ошибок чтения/записи/FLUSH нет. SHA-256 исходной fixture до и после одинаков: `7e5aa509865198a5b41412ef790bf732027452c07f5c413a357f56be42dedccc`; запись осталась в QEMU COW overlay.
- EFI image SHA-256: `a2b73d4e3aaf43576cdb4d7079cc51d69393f08cbe36cec944cf7c80d5a8c308`; общий build image SHA-256: `dc737de56f756bf37fc848a2188dbc4b534bcb3df9c203deba73b63ab937e88c`.

## Границы доказательства

Проверен один доверенный FS-01 service и один владелец file handle на одной UP/QEMU FAT32-compatible fixture. Не проверены отдельный враждебный CPL3-отправитель именно для syscall 101–103, повторное использование всех capability slots, lifecycle cleanup при аварийном завершении владельца, произвольные права/операции, физический носитель, power-loss и полная K8-регрессия. Этот PASS укрепляет SAFE-09, но не закрывает его критерии целиком.

## Артефакты и резерв

Сборочные и гостевые отчёты, исходная трасса и снимок: `TEMP/stage1020-file-cap-final/` (материал в рабочем архиве). QEMU acceptance JSON сохранён как `qemu-acceptance.json`. Предэтапный Office Git snapshot: `e9840fcd8e3f7587e976982c160158118a166d44`.
