# Этап 708 — UI-09: закрытие kernel NIC TX queue

**Статус:** primitive явного закрытия и очистки очереди реализован; native 26/26 PASS; EFI build PASS. UI-09 остаётся в работе.

## Реализация

В `src/kernel/core/platform_network.gsl` добавлено `сеть_nic_tx_очередь_закрыть`. Вызов требует внутреннего допуска и совпадения owner + generation endpoint. После quiesce NIC consumer он обходит все слоты, очищает полную фиксированную область payload, токен и descriptor metadata, обнуляет head/tail/count и инвалидирует signature/version. Повторное использование закрытой очереди отвергается.

Действие не останавливает реальный драйвер и не вызывается автоматически при завершении компонента: в текущем коде ещё нет NIC consumer и реестра, связывающего все очереди с lifecycle владельцев. Следующий kernel шаг должен добавить такое владение и гарантированный порядок stop/quiesce → scrub/close → освобождение памяти, до подключения аппаратного TX.

## Проверка

- `python -m unittest tests.kernel.test_network_parser -v` — **26/26 PASS**. Новый сценарий проверяет отказ чужому владельцу и без допуска, очистку полной payload-области, обнуление signature/version, отказ повторному close и push после закрытия.
- `python tools/host/build.py --out TEMP/stage708-net-tx-close` — **EFI build PASS**, 9 компонентов, 2,012,672 байта; EFI SHA-256 `690992b8c60a7b84d0b2ed2915a4bad2437aa5d7eedc094b7d431a5076af949f`; image SHA-256 `0305d3a9e4c8f098f16d5ab6c04ea825760407aef07bdc7f321151041a011fdd`.
- QEMU/guest, физический NIC, DMA, IRQ и LAN не запускались. Флешка не изменялась.

## Граница

Подтверждена только внутренняя операция закрытия очереди. Нет автоматического hook в lifecycle компонента, зарегистрированного набора очередей, аппаратного NIC consumer, DMA/IRQ передачи, CPL3 network API или удалённого bridge. UI-09 не закрыт.

## Файлы

- `src/kernel/core/platform_network.gsl` — 1 354 строки, kernel networking primitives.
- `tests/kernel/test_network_parser.py` — 674 строки, native harness, 26 сценариев.
- `docs/roadmap/KERNEL_CHECKLIST.md` — 909 строк; UI-09 остаётся частично реализованным.
- `docs/roadmap/KERNEL_ROADMAP.md` — 140 строк; запись этапа 708.
- `CHANGELOG.md` — 4 506 строк; запись этапа 708.
- `docs/stages/KERNEL_STAGE_708.md` — этот отчёт, 32 строки.
- `docs/reports/control-center/UI-09-NETWORK-TX-CLOSE-708.md` — 9 строк, карточка отчёта Control Center.
- `work/control-center/UI-09-NETWORK-stage.json` — 6 строк, событие Control Center.

Предэтапный Office Git snapshot: `f3a01aaefc5c8f95b6a3f64d621b99937777cf92`.
