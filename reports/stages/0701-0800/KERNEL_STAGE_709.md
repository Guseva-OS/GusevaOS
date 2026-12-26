# Этап 709 — UI-09: реестр и очистка kernel NIC TX очередей

**Статус:** bounded registry и owner cleanup primitive реализованы; native 28/28 PASS; EFI build PASS. UI-09 остаётся частичным.

## Реализация

В `src/kernel/core/platform_network.gsl` добавлены инициализация, валидация, привязка и owner cleanup реестра TX-очередей. Запись содержит queue pointer/size, component owner и полный generation handle endpoint. Привязка проверяет внутренний допуск, корректную очередь, совпадение owner/endpoint, отсутствие alias с реестром, дубликата и перекрытия другого зарегистрированного диапазона.

Очистка требует флаги разрешённого kernel вызова и quiesced consumer. Она сначала проверяет каждую очередь владельца; если одна запись повреждена, не меняет ни очередь, ни реестр. После успешного preflight вызывает stage 708 scrub/close для каждой очереди, очищает её запись и уменьшает active count. Владелец без сетевых очередей даёт успешный no-op.

Это пока отдельный kernel primitive: реестр не закреплён в runtime state и `p_reap` его не вызывает автоматически. До автоматического hook нужно выделить/инициализировать kernel-owned storage, остановить соответствующий NIC consumer до scrub и доказать порядок очистки на реальном lifecycle пути.

## Проверка

- `python -m unittest tests.kernel.test_network_parser -v` — **28/28 PASS**. Проверены отказ владельцу/полномочию, duplicate/overlapping binding, очистка нескольких очередей, preflight без частичной очистки при повреждённой второй очереди, invalidation, scrub обоих payload и no-op без очередей.
- `python tools/host/build.py --out TEMP/stage709-net-tx-registry` — **EFI build PASS**, 9 компонентов, 2,017,792 байта; EFI SHA-256 `3e80e22c5067c31644608c07653a147504095c37ec17989994d5e3b65dc2f8e5`; image SHA-256 `97cbd6d4b201190f5c1c6b00a8669a843e8d716a87b996a3bd42b898e5ee44ea`.
- QEMU/guest, физический NIC, DMA, IRQ и LAN не запускались. Флешка не изменялась.

## Граница

Подтверждён lifecycle cleanup primitive в native GSL и компиляция EFI. Автоматического вызова из `p_reap`, хранения реестра в runtime, NIC consumer/quiesce, сетевого CPL3 syscall/IPC, физической передачи или удалённого моста нет. UI-09 не закрыт.

## Файлы

- `src/kernel/core/platform_network.gsl` — 1 523 строки, network kernel actions и bounded queue registry.
- `tests/kernel/test_network_parser.py` — 752 строки, native harness, 28 сценариев.
- `docs/roadmap/KERNEL_CHECKLIST.md` — 909 строк; UI-09 остаётся частично реализованным.
- `docs/roadmap/KERNEL_ROADMAP.md` — 142 строки; запись этапа 709.
- `CHANGELOG.md` — 4 513 строк; запись этапа 709.
- `docs/stages/KERNEL_STAGE_709.md` — этот отчёт, 34 строки.
- `docs/reports/control-center/UI-09-NETWORK-TX-REGISTRY-709.md` — 9 строк, отчёт Control Center.
- `work/control-center/UI-09-NETWORK-stage.json` — 6 строк, событие Control Center.

Предэтапный Office Git snapshot: `e2cf382fca64a7214a23d5568acdf19f9d670afb`.
