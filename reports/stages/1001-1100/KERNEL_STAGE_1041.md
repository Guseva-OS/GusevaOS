# Этап 1041 — SAFE-09: kernel-owned namespace для встроенных пакетов

**Результат: ограниченный UP/QEMU PASS.** Ядро теперь отказывает в выдаче файловой capability для object ID, совпадающих с индексами доверенного boot package catalog. В текущем `blk-route` профиле все четыре каталожных ID были проверены через живой OPEN/READ IPC ticket. SAFE-09 критерий 1 остаётся открытым: runtime system-package store и операции create/replace/truncate/rename ещё не реализованы и не проверены.

## Изменения

- Добавлен kernel-side классификатор `p_file_is_boot_catalog_object`: ID `1..package_count` зарезервированы за kernel-owned boot catalog.
- `p_file_object_issue` возвращает `IPC_DENIED` для зарезервированных ID до создания capability. Для обычного высокоразрядного FS object ID прежний scoped-capability маршрут сохраняется.
- FS-01 в целевом профиле пробует выдать READ-capability на каждый ID `1..4` по живому IPC ticket. Неожиданно созданная capability немедленно закрывается; гостевой PASS-маркер допускается только если все четыре запроса получили `IPC_DENIED`.
- Host acceptance требует маркер `FS01_KERNEL_PACKAGE_NAMESPACE_PASS` и не выдаёт PASS, если гостевая матрица отсутствует.

## Проверка

Предэтапный Office Git snapshot: `5a8ec28c7a000121d29f9b811309c48b61f4be2e`.

Сборка:

```powershell
python -X utf8 tools/host/build.py --platform-case blk-route --platform-count 4 --blk-request-count 1 --blk-request-lba 0 --blk-fixture-sectors 66581 --blk-repeat-requests 4 --blk-fs-multicluster --blk-fs-open-path-test --blk-fs-kernel-cap-matrix --out TEMP/stage1041-kernel-package-namespace
```

QEMU:

```powershell
python -X utf8 tools/host/qemu_acceptance.py --build TEMP/stage1041-kernel-package-namespace --timeout 90
```

Сборка успешна; QEMU 11.1.0 q35/TCG, UP/128 MiB завершился `result=PASS`, `cpu_halted=true`. Boot catalog содержит 4 записи. Гостевой маркер `FS01_KERNEL_PACKAGE_NAMESPACE_PASS: boot-catalog object IDs 1..4 denied at kernel cap issue` прошёл host acceptance вместе с `FS01_KERNEL_CAP_RIGHTS_MATRIX_PASS` и `FS01_OPEN_PATH_READ_PASS`. Возвращено 160 страниц, `faults=0`, штатный `KERNEL: halt`.

QMP: 11 чтений / 5,632 Б, 0 записей и 0 Б записей. Fixture SHA-256 до/после одинаков: `7e5aa509865198a5b41412ef790bf732027452c07f5c413a357f56be42dedccc`. EFI: 2,164,736 Б; диск: 17,825,792 Б. Образ SHA-256: `26de4f114c683b19a10d5972b7b41e7995b3e470432d21b9b335527681c663c6`.

Артефакты: `TEMP/stage1041-kernel-package-namespace/boot-report.json`, `boot.log`, `build-report.json`.

## Границы

Проверено ядровое резервирование четырёх индексов загрузочного каталога и отказ выдачи capability для них на одном UP/QEMU маршруте. Это не файловый каталог системных объектов на runtime-томе и не проверка атакующих create/replace/truncate/rename операций. Не подтверждены production trust provisioning, отдельная подпись GUP1, атомарное обновление/rollback, полная K8 и физический носитель. Поэтому SAFE-09 критерий 1 остаётся открытым; SAFE-09 в целом не закрыт.
