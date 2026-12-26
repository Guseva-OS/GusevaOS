# Этап 966 — SAFE-09 / FS-01: отдельная файловая служба CPL3

**Статус этапа: PASS в заявленном ограниченном объёме.** Карточка 966 завершена; SAFE-09 и FS-01 в целом остаются открытыми.

## Результат

Подтверждён гостевой read-only маршрут с отдельной CPL3 файловой службой и generation-bound object handle:

`CPL3 file client → CPL3 file service → CPL3 BLK service → CPL3 ATA driver`.

Клиент открыл `HELLO.TXT`, получил ненулевой handle, передал guessed handle и получил `IPC_DENIED`, прочитал объект, закрыл handle и получил `IPC_STALE` при повторном обращении к закрытому handle. Клиент выставляет маркер завершения только после успешной проверки всех ответов; supervisor сообщил `client_completion=COMPLETED`, все четыре компонента завершились, а гостевой CPU дошёл до `KERNEL: halt`.

## Приёмка

Сборка:

```powershell
python tools/host/build.py --platform-case blk-route --platform-count 4 --blk-request-count 1 --blk-request-lba 0 --blk-fixture-sectors 66581 --blk-repeat-requests 4 --blk-fs-multicluster --out TEMP/stage966-file-service-handles-r16
```

Гостевой прогон:

```powershell
python tools/host/qemu_acceptance.py --build TEMP/stage966-file-service-handles-r16 --timeout 45
```

Обе команды завершились с кодом 0. QEMU 11.1.0, q35/TCG, UEFI, 128 МиБ, 1 CPU: `result=PASS`, `cpu_halted=true`. Supervisor: 4 компонента созданы и завершены, 97 страниц возвращено, 0 faults; клиент `COMPLETED`. Гостевые маркеры включают `FAT32_BPB_PASS`, `FAT32_READ_PASS`, `FAT32_MULTICLUSTER_PASS`, FAT-chain rejection matrices, `BLK_ROUTE_PASS` и `KERNEL: halt`. QMP: 6 чтений / 3072 байта, 0 failed reads, 0 writes; SHA-256 fixture до/после одинаков: `a7990f7a25e74754cc139dd830e6403c276b231caeebd3758470e999cc565916`.

Образ `TEMP/stage966-file-service-handles-r16/guseva-p0.img`: 17 825 792 байта, SHA-256 `2cac9dacb08efd1bf3ee0876a11da52ac31d5223654fc0b2e0610ed1ad9bda7`.

## Границы результата

Это ограниченная UP/QEMU-приёмка read-only fixture и жизненного цикла одного клиентского handle. Она не доказывает защиту от отдельного второго/чужого IPC-отправителя, повторное выделение объекта с проверкой старого поколения после reopen, cleanup при аварийном завершении владельца, запись/FLUSH, физический накопитель или общую K8/SMP-регрессию. Следующие критерии SAFE-09 остаются открытыми.

## Изменённые исходники этапа

- `src/services/fs01_файловая_служба.gsl`
- `src/apps/fs01_клиент_запроса.gsl`
- `tools/host/app_build.py`
- `tools/host/build_impl.py`
- `src/kernel/arch/x86_64/platform_codegen.py`
- `src/kernel/core/platform_acceptance.gsl`
- `tools/host/platform_check.py`

Предэтапный резерв зафиксирован в Office Git: `88625ae5546e8ecfd3e13f3afc2fa32c9493f8c3`.
