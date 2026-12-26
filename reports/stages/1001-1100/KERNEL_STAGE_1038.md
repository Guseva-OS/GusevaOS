# Этап 1038 — SAFE-09: политика записи в системные объекты

**Статус: ограниченный UP/QEMU PASS.** Критерий 1 SAFE-09 продвинут, но остаётся открыт: проверена политика resolver для synthetic system-class handles, но runtime system-package store и его create/replace/truncate/rename интерфейс ещё не реализованы и не приняты.

Предэтапный Git snapshot: `c16a2a020ce185fd9aea3e1301123554df7a0154`. Работа выполнена в канонической папке проекта C. Физический тестовый ПК недоступен.

## Изменения

- Общий resolver FS-01 принимает класс объекта. Для system-class разрешены `READ` и `CLOSE`; `WRITE` и `READ|WRITE` запрещены даже при расширенной маске прав. Неизвестный класс завершается отказом.
- Гостевая матрица дополняет 11 существовавших решений пятью случаями: system-read, system-write с RW, system-combined с RW, system-close и unknown-kind; всего 16 проверок.
- Host acceptance профиля `blk-route` теперь требует маркеры этой матрицы и различает её от общих FAT32 root-file профилей.
- Исправлен профильный критерий успешного сквозного маршрута: PASS требует завершения FS-01 rights/open-child сценария, а не не относящегося к нему старого root-file счётчика.

## Проверка

- Сборка `TEMP/stage1038-final11`: PASS. EFI 2,165,248 Б; диск 17,825,792 Б.
- QEMU 11.1, q35/TCG, UP/128 MiB: PASS, гостевая система завершилась штатным halt.
- `boot-report.json`: `result=PASS`, `cpu_halted=true`, образ SHA-256 `b246f65b72038a3586fde4e3abedeeacf00a307f68713ff85ccf544ccc2dc1c3`.
- `boot.log`: `FS01_HANDLE_RIGHTS_MATRIX_PASS cases=16`, `FS01_PUBLIC_WRITE_IPC_DENIED_PASS`, `FS01_OPEN_CHILD_LIFECYCLE_PASS`, профильный `BLK_ROUTE_PASS`, `faults=0`, `KERNEL: halt`.
- Это ограниченный однопроцессорный QEMU результат; он не доказывает runtime store, общую K8-регрессию, физический носитель или безопасность обновления системного пакета.

## Артефакты и границы

Первичные материалы сохранены в `TEMP/stage1038-final11/`: `boot-report.json`, `boot.log`, `build-report.json`, образ, QEMU-снимок и дампы диагностики. Предыдущие неуспешные попытки сохранены в TEMP и не удалялись.

Следующий необходимый результат для критерия 1 — реальный защищённый runtime system-object/package-store путь с гостевой атакующей матрицей create/replace/truncate/rename и доказательством отказа до изменения активного объекта. Этап 1038 этого не реализует. SAFE-09 остаётся открыт.
