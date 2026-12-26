# Этап 933 — SAFE-09: отказ BLK-01 по ненулевому reserved

**Статус этапа: PASS — один ограниченный UP/QEMU-профиль. SAFE-09 остаётся открыт.**

## Критерий

Клиент BLK-01 отправляет дескриптор с reserved=1. Служба блоков должна отклонить его с кодом 8 до передачи запроса CPL3-драйверу. Клиент получает отказ с нулём завершённых секторов; все три компонента завершаются без faults; QEMU подтверждает отсутствие чтений/записей ATA и неизменность дискового fixture.

## Реализация

- Добавлен host-флаг --blk-nonzero-reserved-test; значение передаётся клиенту через data+3992. Ячейка data+4072 занята маркером профиля 79, поэтому она не используется для настройки теста.
- CPL3-клиент копирует флаг в поле reserved дескриптора и ожидает код отказа 8; служба сохраняет поле, отклоняет ненулевое значение до IPC-вызова драйвера и возвращает отказ клиенту.
- Приёмка ядра читает настройку у записи клиента и независимо проверяет результат отказа reserved, не используя общий предикат отказа токена.
- Host acceptance проверяет профильный guest-маркер и счётчики компонентов. QEMU verifier сверяет IPC_EMPTY с ABI-значением из src/kernel/core/ipc_abi.gsl и отдельно проверяет ATA block statistics и hash fixture.

## Предэтапный snapshot

Office Git, branch backup/stage-snapshots: 7d885f166b3dc25aea629f3cf3efd07b0fcd7be7 (933 — SAFE-09: отказ BLK-01 по ненулевому reserved).

## Приёмка

Сборка: python tools/host/build.py --platform-case blk-route --blk-nonzero-reserved-test --blk-expect-reject --blk-request-count 1 --blk-request-lba 2 --out TEMP/stage933-blk-reserved

QEMU: python tools/host/qemu_acceptance.py --build TEMP/stage933-blk-reserved --timeout 30

Обе команды завершились с кодом 0. QEMU 11.1, q35/TCG, UP, 128 MiB, UEFI; результат PASS, CPU остановлен, итоговый образ SHA-256 6e0fb740d3b8bfff8cac326b52e15e30ef5336e4f063c7e5428a331c4a2fffaf.

Гостевой журнал подтверждает reserved=1, service error 8, клиентский статус 6, завершённые сектора 0, IPC_EMPTY вместо передачи драйверу; BLK_ROUTE_REJECT_PASS. Три компонента запущены и завершены, освобождено 54 страницы, faults=0. QMP: ATA read 0 байт, write 0 операций и 0 байт; fixture SHA-256 до/после одинаковый: 4a6104adfcb0a033a312775179b2e5d8a8d599a3c1acf4e1e6cabdfcc370594f.

## Границы результата

Подтверждён только этот отказной профиль на одном CPU в QEMU. Этап не закрывает SAFE-09, не доказывает физический накопитель, конкурентный TOCTOU, остальные виды ошибок BLK-01 или общую K8-регрессию.

## Артефакты и исходники

- TEMP/stage933-blk-reserved/build-report.json
- TEMP/stage933-blk-reserved/boot-report.json
- TEMP/stage933-blk-reserved/boot.log
- TEMP/stage933-closed-qemu.stdout.log — машиночитаемый результат QEMU acceptance, включая QMP block statistics.
- Изменены: tools/host/build_impl.py, src/apps/blk01_клиент_маршрута.gsl, src/services/blk01_служба_блоков.gsl, src/kernel/core/platform_acceptance.gsl, tools/host/platform_check.py, tools/host/qemu_acceptance.py.
