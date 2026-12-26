# Этап 719 — успешный CPL3 UDP RX copyout

**Дата:** 27 ноября 2026 года  
**Направление:** UI-09 — сетевая архитектура ядра  
**Статус:** прямой нативный success/denial сценарий PASS; QEMU и LAN не проверялись.

## Результат

В сетевой harness добавлен сценарий, вызывающий именно `p_syscall(84)`. Он создаёт компонент с `network_udp`, endpoint и owner-bound RX route, затем подготавливает CPL3-буфер с действующим User/RW/NX PTE и помещает датаграмму в FIFO.

При замене PTE на read-only syscall возвращает `IPC_BAD_POINTER`; выходные 64 байта остаются прежними, а очередь сохраняет одну датаграмму. После возврата User/RW/NX syscall возвращает длину payload 5, выдаёт шесть слов метаданных `(sequence, source IPv4, destination IPv4, source port, payload length, flags)` и `HELLO`, затем подтверждает запись. Повторный вызов возвращает `IPC_EMPTY`.

## Проверки и ограничения

`python -m unittest tests.kernel.test_network_parser -v` — PASS, 43/43. Включены прямые проверки syscall 84 из этапов 718 и 719, UDP parser, endpoint/route, bounded FIFO и peek/commit.

Это нативное исполнение GSL через host harness с синтетическим page-table состоянием. Оно не доказывает загрузку/выполнение данного сценария в QEMU или физическом CPL3 и не подтверждает сетевой драйвер. NIC RX/TX consumer, production DMA/IRQ и физический LAN остаются открытыми; UI-09 не принят.

Предэтапный Office snapshot: `2055777455d895ae0406db06b324a2a84438050b`.

Подробная инвентаризация — в отчёте Control Center (материал в рабочем архиве).
