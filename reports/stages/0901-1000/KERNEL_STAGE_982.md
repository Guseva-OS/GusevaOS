# Этап 982 — SAFE-09 / FS-01: права файлового handle — PASS, ограниченный

**Итог:** файловая служба связывает доступ к объектному handle с разрешённым действием. SAFE-09 остаётся открытым.

Предэтапный Office Git snapshot: `d9529e58adb2bdc8e6b3fc994a771167add0885d`.

## Реализация

- `fs_handle_resolve` теперь получает маску прав handle и требуемое право операции. Разрешение выдаётся только при активных объекте и томе, совпадении handle и владельца, а также наличии требуемого бита.
- Тестовый объект получает только право чтения (`1`). Чтение требует бит `1`, закрытие не требует дополнительных битов, а закрытие очищает маску объекта вместе с active state.
- Матрица handle запускает resolver для того же владельца и handle с требуемым правом записи (`2`). Гость должен получить `IPC_DENIED`; маркер проверяет, что отказ произошёл внутри файловой службы до BLK/ATA dispatch.
- Host acceptance теперь требует гостевой маркер `FS01_OWNER_WRITE_RIGHTS_PASS`, а не полагается только на снимок экрана или host-side данные.

## Приёмка

Сборка: `python tools/host/build.py --platform-case blk-route --platform-count 4 --blk-request-count 1 --blk-request-lba 0 --blk-fixture-sectors 66581 --blk-repeat-requests 4 --blk-fs-multicluster --blk-fs-handle-matrix --out TEMP/stage982-handle-rights-pass` — PASS.

QEMU: `python tools/host/qemu_acceptance.py --build TEMP/stage982-handle-rights-pass --timeout 40` — PASS, QEMU 11.1, q35/TCG, UP, 128 MiB. Гостевой маркер подтвердил `granted mask=1`, `required mask=2`, `denial result=IPC_DENIED`; основной маршрут также выдал `BLK_ROUTE_PASS`. В журнале присутствуют `PLATFORM: components=4`, `spawned=4`, `released pages=100`, `faults=0`, `common execution IPC resources devices verified` и `KERNEL: halt`.

QMP подтвердил 6 секторных чтений (512 Б каждый), 0 успешных/ошибочных записей и 0 FLUSH. Использован QEMU snapshot overlay; fixture имеет SHA-256 `a7990f7a25e74754cc139dd830e6403c276b231caeebd3758470e999cc565916`. В этой кампании storage не изменялось.

## Границы

Проверен общий resolver прав файловой службы на госте, но не новый публичный IPC write-запрос: тест непосредственно вызывает авторизационный resolver. Это не доказывает kernel-enforced право на запись, TOCTOU-безопасность, атомарность/восстановление файловой системы, физическую долговечность или полный SAFE-09. QEMU сообщил `running` при `cpu_halted=true` на момент снимка, хотя гостевой `KERNEL: halt` подтверждён.

## Файлы и артефакты

Исходники/проверка: `src/services/fs01_файловая_служба.gsl` (537 строк), `src/kernel/core/platform_acceptance.gsl` (2843 строки), `tools/host/platform_check.py` (5969 строк). `src/apps/fs01_клиент_запроса.gsl` (121 строка) использовался в исходной гостевой последовательности без добавления тестового IPC-обмена.

Отчёт Control Center: SAFE-09-FS01-HANDLE-RIGHTS-982.md (материал в рабочем архиве). Сборка и QEMU-артефакты находятся в `TEMP/stage982-handle-rights-pass/` (`build-report.json`, `boot-report.json`, `boot.log`, `guseva-p0.img`, `screen.png`, `screen.ppm` и промежуточные объектные файлы).
