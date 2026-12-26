# Этап 702 — UI-09: внутренний UDP RX dispatch в ядре

**Статус:** внутренний dispatch parser → endpoint → receive queue реализован; 15 native-сценариев PASS; EFI build PASS. UI-09 не завершён.

## Реализация

Добавлено действие `сеть_udp_кадр_доставить` в `src/kernel/core/platform_network.gsl`:

1. До обработки кадра проверяются listener registry, queue и раздельность их kernel buffers от выходных metadata.
2. Вызывается Ethernet II / IPv4 / UDP parser с checksum и bounds checks.
3. Listener определяется по UDP destination port; endpoint handle/generation и владелец сверяются с привязанной очередью.
4. Payload копируется в очередь; queue сохраняет адреса/порты и sequence token для двухфазного peek/commit.

Неверный кадр, неизвестный порт, stale endpoint, чужой queue owner, короткий буфер и пересекающиеся диапазоны не доставляются. Это internal kernel operation, не публичный syscall.

## Проверка

- `python -m unittest tests.kernel.test_network_parser -v` — **15/15 PASS**. Помимо parser и queue lifecycle проверен полный native путь от Ethernet кадра через destination-port lookup до owner-bound queue, а также отказы по неверному checksum, неизвестному порту и несовпадающему владельцу.
- `python tools/host/build.py --out TEMP/stage702-net-rx-dispatch` — **EFI build PASS**, 9 компонентов; EFI SHA-256 `6989d4c5f67b592bd01aef6703395212f644f68aa58830f5a824d332b579ebfd`; disk image SHA-256 `113065b5562818125f59569279d647195bb689ecda357ea2bc81ab68eb19d134`.
- QEMU/guest, NIC, DMA, IRQ, real LAN и syscall/IPC delivery не запускались. Изменений USB/флешки нет.

## Граница и следующий шаг

Dispatch получает queue buffer от внутреннего kernel caller; таблица endpoint’ов пока не хранит указатель на queue и нет общего runtime routing map. Не реализованы сериализованный CPL3 copyout wrapper, syscall/IPC права, runtime NIC RX/TX, BAR/IRQ leases и production DMA/IOVA. Следующий шаг — закрепить очередь за endpoint в kernel-owned routing state и добавить сериализованный receive syscall wrapper с user-buffer preflight/copyout/commit; аппаратный NIC transport по-прежнему ждёт DEV-04 production DMA.

## Файлы

- `src/kernel/core/platform_network.gsl` — parser, registry, receive queue и RX dispatch, 644 строки.
- `tests/kernel/test_network_parser.py` — native acceptance harness, 361 строка.
- `docs/roadmap/KERNEL_CHECKLIST.md` — актуальный статус UI-09, 909 строк.
- `docs/roadmap/KERNEL_ROADMAP.md` — сводка этапа, 128 строк.
- `docs/architecture/PLATFORM_DEVICE_INVENTORY.md` — границы сетевого пути, 38 строк.
- `CHANGELOG.md` — запись этапа, 4469 строк.
- `docs/stages/KERNEL_STAGE_702.md` — этот отчёт, 37 строк.
- `docs/reports/control-center/UI-09-NETWORK-RX-DISPATCH-702.md` — отчёт CRM, 9 строк.
- `work/control-center/UI-09-NETWORK-stage.json` — запись этапа для Control Center, 6 строк.

Предэтапный Office Git snapshot: `11dd0097db86cf8cb827ecc9337aecb7c569fae0`.
