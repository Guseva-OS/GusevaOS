# Этап 931 — SAFE-09: отказ на коротком IPC payload до BLK-драйвера

**Статус этапа: PASS — один ограниченный UP/QEMU-профиль. SAFE-09 остаётся открыт.**

## Критерий

В существующем BLK-01 маршруте клиент отправляет IPC-сообщение длиной 4095 байт; после 64-байтового заголовка в нём остаётся 4031 байт payload, а служба запрашивает 4032 через syscall 55. Ядро должно отказать с `IPC_BAD_MESSAGE` до передачи запроса драйверу и до ATA I/O; служба возвращает клиенту `FAILED`, а маршрут штатно завершается без fault и утечки компонентов.

## Реализация приёмки

Исправлена проверка host-side trace в `tools/host/platform_check.py`: она учитывает диагностические строки между полями syscall 8, сверяет заранее выданные в boot manifest IPC-права вместо ожидания runtime syscall 77 и требует принятого/dequeued отказного ответа. Проверка остаётся строгой к порядку syscall 55/78, отсутствию driver dispatch/ATA I/O, трём компонентам, завершению и `faults=0`.

## Предэтапный snapshot

Office Git, branch `backup/stage-snapshots`: `5df6f1e0082e58c1f640af1f22f7272a99315013`.

## Приёмка

Сборка:

```text
python tools/host/build.py --out TEMP/stage931-blk-short-payload --platform-case blk-route --blk-request-count 1 --blk-request-lba 2 --blk-expect-reject --blk-short-payload-test
```

QEMU:

```text
python tools/host/qemu_acceptance.py --build TEMP/stage931-blk-short-payload --timeout 30
```

Обе команды завершились успешно; использованы один целевой build и один QEMU run, без матрицы вариантов. Зафиксированный отчёт `TEMP/stage931-blk-short-payload/boot-report.json`: QEMU 11.1, q35/TCG, 128 MiB, 1 CPU, UEFI; `result=PASS`, `cpu_halted=true`. Гостевой маркер `BLK_ROUTE_REJECT_PASS`. `boot.log` подтверждает 3 компонента, 3 spawned, `faults=0`, освобождение 53 страниц и завершение ядра. Syscall 55 отказал по payload 4031 байт при запросе 4032 с `IPC_BAD_MESSAGE`; syscall 78 и ATA dispatch не выполнялись. QEMU block read/write operations/write bytes — 0. Fixture SHA-256 до и после совпадает: `4a6104adfcb0a033a312775179b2e5d8a8d599a3c1acf4e1e6cabdfcc370594f`. Итоговый образ SHA-256: `7e0f91acd46bb1315eab531908390cbc9922df5d8353791478d1eb111547a4a6`.

## Границы

Это один короткий payload в однопроцессорном QEMU-профиле. Этап не подтверждает полный диапазон длин и forged-token случаев, cancel/timeout/device-error/owner-exit cleanup, физическое устройство, файловую службу, TOCTOU/атомарное восстановление или общую K8-регрессию; SAFE-09 не закрывается.

## Файлы этапа

- Изменён `tools/host/platform_check.py`: validator для короткого payload учитывает фактический boot-time grant и проверяет отказ/cleanup; всего 5346 строк после изменения.
- Создан `docs/stages/KERNEL_STAGE_931.md` — этот отчёт, 43 строки.
- Создан `docs/reports/control-center/SAFE-09-BLK-SHORT-PAYLOAD-931.md` — краткая карточка, 10 строк.
- Обновлены `CHANGELOG.md` (6087 строк), `docs/roadmap/KERNEL_ROADMAP.md` (352 строки) и `docs/roadmap/KERNEL_CHECKLIST.md` (1112 строк); эти числа — полные размеры файлов, не число добавленных строк. Отмечены ограниченный PASS и оставшийся открытым SAFE-09.
