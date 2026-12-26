# Этап 1030 — SAFE-09 / FS-01: межкомпонентная изоляция READ file-cap

**Статус: ограниченный UP/QEMU PASS.** SAFE-09 критерий 3 получил прямое свидетельство отсутствия утечки данных в одном профиле; критерий и SAFE-09 остаются открытыми.

## Цель и реализация

На реальном `OPEN(path)` файловая служба выдала kernel file-capability владельцу файла. Независимая CPL3 BLK-служба затем попыталась прочитать тот же handle, передав его FS-01 в IPC вместе с собственным общим выходным буфером. FS-01 направляет обычный READ и атакующую пробу в общий `fs01_kernel_file_read_authorize`, который вызывает syscall 102 по живому ticket. Для чужого IPC sender ядро возвратило `IPC_STALE`; отказ произошёл до attach выходной страницы и копирования содержимого.

BLK-служба проверила все 600 байт sentinel в предложенной странице, затем отозвала token, сняла отображение и освободила резерв. Сценарий также сохранил lifecycle-проверки этапа 1029: slot reuse/new generation, отказ старому handle и cleanup владельца.

## Приёмка

Сборка:

```powershell
python -X utf8 tools/host/build.py --platform-case blk-route --platform-count 4 --blk-request-count 1 --blk-request-lba 0 --blk-fixture-sectors 66581 --blk-repeat-requests 4 --blk-fs-multicluster --blk-fs-open-path-test --blk-fs-kernel-cap-matrix --out TEMP/stage1030-fs-cap-read-isolation
```

QEMU:

```powershell
python -X utf8 tools/host/qemu_acceptance.py --build TEMP/stage1030-fs-cap-read-isolation --timeout 90
```

Обе команды завершились с кодом 0. QEMU 11.1.0, q35/TCG, UEFI, 128 MiB, 1 CPU: `result=PASS`, `cpu_halted=true`. UART содержит `FS01_KERNEL_CAP_READ_ISOLATION_PASS: foreign=IPC_STALE buffer=unchanged no_attach=1 slot_reused=1 stale=IPC_STALE owner_exit=cleared` и `BLK_ROUTE_PASS`. В трассе получены buffer token `20`, revoke/unmap/release=`0`, sentinel check=`1`, faults=`0`; запущены 4 CPL3-компонента, возвращено 160 страниц.

QMP: 11 чтений / 5632 Б, failed reads=0, writes=0, FLUSH=0. Fixture SHA-256 до/после совпал: `7e5aa509865198a5b41412ef790bf732027452c07f5c413a357f56be42dedccc`. Образ: SHA-256 `83b3bffc226afbcbfe158161e9fbd70cd799c67982b87e2095eddc74768dbf6a`.

Во время приёмки обнаружено, что host/kernel acceptance читала новые значения buffer lifecycle из страницы клиента, хотя их записывает BLK-служба. Источник диагностики исправлен на страницу BLK-службы; после этого целевая сборка и QEMU завершились PASS. Это исправление устранило ложное отсутствие свидетельства, не ослабляя критерии приёмки.

## Границы

Это один UP/QEMU профиль с четырьмя CPL3-компонентами. Он проверяет конкретный чужой READ sender и неизменность предоставленного выходного буфера, но не полный набор прав для всех файловых операций, дополнительные interleavings, полную K8, SMP, физический накопитель, package store или подписи издателей. SAFE-09 и критерий 3 остаются открытыми.

## Снимок и артефакты

Предэтапный Office Git snapshot: `ad56fb97e3da01e327717b5b882388ed37d86e68` (`backup/stage-snapshots`). Образ и машинные отчёты: `TEMP/stage1030-fs-cap-read-isolation/boot-report.json`, `build-report.json`, `boot.log`.

## Файловая ведомость

Строки, размеры и изменения файлов перечислены в отчёте Control Center: SAFE-09-FS01-READ-ISOLATION-1030.md (материал в рабочем архиве).
