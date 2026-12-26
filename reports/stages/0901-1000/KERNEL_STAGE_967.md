# Этап 967 — SAFE-09 / FS-01: права handle и очистка при выходе владельца

**Статус: PASS в ограниченном UP/QEMU-профиле.** Этап завершён; SAFE-09 / FS-01 остаётся открытым.

## Цель и результат

Одним сквозным сценарием подтверждены изоляция file handle между CPL3-клиентами, отказ устаревшему поколению после повторного открытия и очистка владения файловой службы после завершения клиента-владельца.

Гостевой клиент завершил последовательность только при корректных ответах файловой службы. Служба обработала отдельную пробу от чужого отправителя и вернула `IPC_DENIED`; после выхода владельца `wait-child` вернул 0, ошибка службы — 0, прогресс — 5, cleanup marker — 1. Объект и том после выхода имеют `active=0`. Клиентский сценарий повторного открытия подтвердил, что handle старого поколения не принимается. Все четыре CPL3-компонента завершились, гостевой процесс остановился штатно.

## Приёмка

Сборка:

```powershell
python tools/host/build.py --platform-case blk-route --platform-count 4 --blk-request-count 1 --blk-request-lba 0 --blk-fixture-sectors 66581 --blk-repeat-requests 4 --blk-fs-multicluster --blk-fs-handle-matrix --out TEMP/stage967-fs-handle-matrix-r37
```

QEMU:

```powershell
python tools/host/qemu_acceptance.py --build TEMP/stage967-fs-handle-matrix-r37 --timeout 30
```

Обе команды завершились с кодом 0. QEMU 11.1.0, q35/TCG, UEFI, 128 МиБ, 1 CPU: `result=PASS`, `cpu_halted=true`. В журнале подтверждены `FS-01 handle matrix: authorization result=IPC_DENIED`, `owner-exit cleanup=1`, `service error=0`, `service progress=5`, `object active after owner exit=0`, `volume active after owner exit=0` и `BLK_ROUTE_PASS`. Клиент `COMPLETED`; 4 компонента созданы, 98 страниц возвращено, `faults=0`.

Повторно прошли FAT32-совместимый read-only fixture и связанные групповые проверки: `FAT32_BPB_PASS`, `FAT32_READ_PASS`, `FAT32_ROOT_CHAIN_PASS`, `FAT32_ROOT_CHAIN_MATRIX_PASS`, `FAT32_CHAIN_MATRIX_PASS`, `FAT32_BPB_MATRIX_PASS`, `FAT32_DIRECTORY_MATRIX_PASS`, `FAT32_NAME_MATRIX_PASS`. QMP: 6 чтений / 3072 байта, 0 ошибок чтения, 0 записей. SHA-256 fixture до/после совпал: `a7990f7a25e74754cc139dd830e6403c276b231caeebd3758470e999cc565916`.

Сборка EFI: 1 865 216 байт, SHA-256 `c586b7bca7a3451fc0d6c2ce875140e2530ad8dbfc7c5527259423dc9527d3db`. Образ: 17 825 792 байта, SHA-256 `f559310a1310a86be8a175bf5d6d22270099b4304aacde15e8c1635cbe41f4c3`.

## Найденное и исправленное

Гостевая файловая служба записывала новые поля диагностики handle-matrix по адресам, уже используемым FAT32-метриками. Из-за этого тестовые данные портили evidence FAT32 и host acceptance сообщал, что root chain не была проверена. Поля матрицы перенесены в отдельный участок данных; необходимые результаты FAT32 и состояния службы копируются в ядро до `p_end`, пока страницы CPL3-службы ещё доступны. Host acceptance теперь читает подтверждения FAT32 из этого snapshot, а не из памяти завершившегося компонента.

## Границы

Подтверждён один однопроцессорный QEMU-сценарий с read-only fixture. Это не проверка физического накопителя, записи/FLUSH, восстановления после сбоя, SMP, полной K8-регрессии или всей файловой системы. SAFE-09 / FS-01 не закрываются этим этапом.

Предэтапный резерв Office Git: `d043b9ccc510e440dcf9ee5487396b690196fc56`.

## Созданные отчётные файлы

- `docs/stages/KERNEL_STAGE_967.md` — 53 строки.
- `docs/reports/control-center/SAFE-09-FS01-HANDLE-OWNER-CLEANUP-967.md` — 32 строки.

## Основные изменённые файлы

- `src/apps/fs01_клиент_запроса.gsl`
- `src/services/fs01_файловая_служба.gsl`
- `src/kernel/core/platform_runtime.gsl`
- `src/kernel/core/platform_acceptance.gsl`
- `tools/host/platform_check.py`
- `tools/host/qemu_acceptance.py`
