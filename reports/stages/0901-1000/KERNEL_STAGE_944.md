# Этап 944 — SAFE-09: отмена запроса и завершение владельца BLK-01

**Статус: PASS в QEMU UP. SAFE-09 остаётся открыт.**

## Проверенные сценарии

1. **Отмена queued-запроса до ATA dispatch.** CPL3-клиент отправил cancelable BLK-01 request и отменил билет syscall 53. Клиент подтвердил IPC_CANCELLED; служба не получила исходный запрос (IPC_EMPTY) и не передала его ATA-драйверу.
2. **Завершение владельца до dispatch.** Клиент отправил cancelable запрос и завершился до обработки службой. Ядро сделало старое поколение компонента неразрешимым (component_resolve=32), старую IPC-ручку — IPC_STALE и удалило ожидающий запрос. Служба получила IPC_EMPTY, не вызвала драйвер и не отправляла ответ завершившемуся клиенту.

## QEMU/QMP приёмка

QEMU 11.1.0, q35/TCG, UEFI, 128 MiB, один CPU. Оба профиля завершились PASS, ядро штатно остановилось. Для owner-exit образ SHA-256: 7d3fbfcdd810b1465a01619c3e449babc39af34a7e9d1e8693d385657c836ad2.

QMP в owner-exit профиле: rd_operations=0, failed_rd_operations=0, rd_bytes=0, wr_operations=0, wr_bytes=0. SHA-256 дисковой фикстуры до/после одинаков: 4a6104adfcb0a033a312775179b2e5d8a8d599a3c1acf4e1e6cabdfcc370594f. Гостевой маркер: BLK_ROUTE_OWNER_EXIT_PASS.

В обоих сценариях запущено 3 CPL3-компонента, faults=0, освобождено 55 страниц. Старый owner ID и capability не восстановились; остаточного запроса владельца нет. Артефакты: отмена (материал в рабочем архиве) и завершение владельца (материал в рабочем архиве).

## Архитектурные границы

Отмена queued-запроса до dispatch подтверждена отдельно от завершения владельца до dispatch. Эти результаты **не подтверждают остановку уже принятой ATA-команды**, отмену операции устройства после dispatch, повторный запуск с новым поколением, физический накопитель, файловую систему или полную K8-регрессию. Следующий BLK-критерий выбирается по чек-листу; SAFE-09 не закрывается.

## Файлы и строки

Изменённые исходники и отчётные файлы (число строк после обновления документации):

- tools/host/build_impl.py — 984
- src/apps/blk01_клиент_маршрута.gsl — 138
- src/services/blk01_служба_блоков.gsl — 115
- src/kernel/core/platform_acceptance.gsl — 2 823
- src/kernel/core/platform_runtime.gsl — 6 455
- tools/host/qemu_acceptance.py — 7 297
- tools/host/platform_check.py — 5 721
- docs/stages/KERNEL_STAGE_944.md — 37
- docs/reports/control-center/SAFE-09-BLK-CANCEL-944.md — 24
- docs/roadmap/KERNEL_CHECKLIST.md — 1 126
- docs/roadmap/KERNEL_ROADMAP.md — 366
- CHANGELOG.md — 6 165
