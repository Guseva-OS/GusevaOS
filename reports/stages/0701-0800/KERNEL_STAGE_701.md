# Этап 701 — UI-09: bounded UDP receive queue

**Статус:** per-endpoint kernel queue реализована; 13 native-сценариев PASS; EFI build PASS. UI-09 остаётся открытым.

## Реализация

В `src/kernel/core/platform_network.gsl` добавлена ограниченная очередь входящих UDP datagram’ов. Один endpoint может иметь до 8 слотов; payload ограничен заданной ёмкостью до 1472 байт. Таблица включает сигнатуру, версию, границы head/tail/count, владельца и generation handle. Проверяются структура, согласованность кольцевых индексов, размеры, порты и адреса.

Ядровой producer может поместить в очередь уже проверенный parser’ом пакет. CPL3-путь задуман двухфазно: `peek` копирует содержимое в временный буфер, не снимая запись; syscall wrapper сначала копирует данные в user output; только затем вызывает `commit`. Ошибка user copyout не должна терять datagram. Peek/commit требуют совпадения владельца и endpoint handle; старые sequence token отклоняются. Сетевые команды эта очередь не исполняет.

## Проверка

- `python -m unittest tests.kernel.test_network_parser -v` — **13/13 PASS**: parser, endpoint registry, bounded queue, owner/port/handle checks, повторный peek, commit/stale, full queue, short output и alias refusals.
- `python tools/host/build.py --out TEMP/stage701-net-udp-queue` — **EFI build PASS**, 9 компонентов; EFI SHA-256 `0af76a640092dce7c1463b9d8bbd9b5b2034ebd98f3fa0aca28b4d86b10b393c`; disk image SHA-256 `66c14686e1dde6bbe5d4cdb8717acafbac469c20fcb6d4db05c7f1c290b2eb24`.
- QEMU/guest, NIC RX/TX, DMA и реальную сеть не запускал. Флешку не изменял.

## Ограничения

Очередь пока не вызывается из packet RX pipeline, не имеет CPL3 syscall/IPC wrapper и не подключена к runtime Ethernet driver. Peek/commit требуют сериализации в UP kernel wrapper; этот контракт ещё не реализован и не проверен. Очередь принимает только payload, прошедший parser и kernel routing; самостоятельная проверка checksum внутри queue action не выполняется. Production DMA/IOVA и BAR/IRQ lease остаются блокирующей зависимостью для реального NIC.

## Файлы

- `src/kernel/core/platform_network.gsl` — UDP parser, endpoint registry и receive queue, 595 строк.
- `tests/kernel/test_network_parser.py` — native harness parser/endpoint/queue, 312 строк.
- `docs/roadmap/KERNEL_CHECKLIST.md` — UI-09 состояние, 909 строк.
- `docs/roadmap/KERNEL_ROADMAP.md` — актуальная сводка, 126 строк.
- `docs/architecture/PLATFORM_DEVICE_INVENTORY.md` — границы сетевого hardware path, 38 строк.
- `CHANGELOG.md` — запись этапа, 4464 строки.
- `docs/stages/KERNEL_STAGE_701.md` — этот отчёт, 32 строки.
- `docs/reports/control-center/UI-09-NETWORK-RX-QUEUE-701.md` — отчёт CRM, 9 строк.
- `work/control-center/UI-09-NETWORK-stage.json` — запись этапа для Control Center, 6 строк.

Предэтапный Office Git snapshot: `484d6275517744b699edce9ae3a2be76718c5baa`.
