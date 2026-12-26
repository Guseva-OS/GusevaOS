# Этап 1039 — SAFE-09: публичная запись в system-class handle

**Статус: ограниченный UP/QEMU PASS; критерий 1 SAFE-09 остаётся открыт.** Публичный CPL3 WRITE-запрос к handle, помеченному system-class и имеющему RW-маску, получил `IPC_DENIED` до BLK/ATA dispatch. Это проверяет реальный FS-01 IPC request path, но не kernel-enforced полномочие и не runtime system-package store.

Предэтапный Office Git snapshot: `c5c38ffb707552686a8e0d013df701d903b5eafa`. Работа выполнена в канонической папке C. Физический тестовый ПК недоступен.

## Изменения

- Сценарий `blk_fs_handle_matrix` теперь помечает тестовый открытый объект как system-class с RW rights, сохраняя user-class случаи в 16-case resolver matrix независимыми.
- FS-01 обслуживает реальный IPC WRITE к этому объекту; acceptance требует kind=1, права=3, ответ `IPC_DENIED` и отсутствие перехода к записи BLK/ATA.
- Acceptance и host verifier требуют отдельные system-class, owner-rights, IPC denial и lifecycle markers.

## Проверка

- Сборка `TEMP/stage1039-system-class-write`: PASS. EFI 2,163,200 Б; диск 17,825,792 Б.
- QEMU 11.1, q35/TCG, UP/128 MiB: PASS; `result=PASS`, `cpu_halted=true`, штатный `KERNEL: halt`.
- Гостевые маркеры: `FS01_SYSTEM_CLASS_RW_HANDLE_PASS: kind=1 rights=3`, `FS01_OWNER_WRITE_RIGHTS_PASS`, 16-case matrix PASS, `FS01_PUBLIC_WRITE_IPC_DENIED_PASS`, `FS01_OPEN_CHILD_LIFECYCLE_PASS`, `faults=0`.
- QMP: 6 чтений / 3,072 Б, 0 записей / 0 Б; fixture SHA-256 до/после `7e5aa509865198a5b41412ef790bf732027452c07f5c413a357f56be42dedccc`.
- Image SHA-256: `ec0420294474aa69a373f626dcc3449fcbeb499f7f524b3302d4c5452a2b99db`.
- `python -m py_compile tools/host/platform_check.py`: PASS.

## Границы

`kind=1` присваивается FS-01 в acceptance-профиле тестовому объекту, который проходит существующий FAT32 путь; это не подтверждает наличие системного package store, подлинность/происхождение объекта или возможность kernel отвергнуть ложную классификацию со стороны службы. Проверен только WRITE; create/replace/truncate/rename, kernel-issued system-object capability, доверенное обновление, atomic activation/rollback, полная K8 и физический носитель не проверены. Поэтому критерий 1 и SAFE-09 остаются открытыми.

Первичные артефакты: `TEMP/stage1039-system-class-write/boot-report.json`, `boot.log`, `build-report.json`, `guseva-p0.img`, `screen.png`, `screen.ppm`, `page-tables.bin`, `memory-report.json`.
