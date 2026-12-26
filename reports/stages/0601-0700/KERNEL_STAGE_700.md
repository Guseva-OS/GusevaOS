# Этап 700 — UI-09: ядровой реестр UDP endpoint’ов

**Статус:** bounded listener registry реализован; 10 native-сценариев PASS; EFI build PASS. UI-09 остаётся открытым.

## Результат

В `src/kernel/core/platform_network.gsl` добавлен реестр UDP listener’ов, предназначенный для будущего ядрового сетевого backend:

- таблица ограничена 32 слотами и проходит проверку сигнатуры, версии, размера, выравнивания, состояний и согласованности счётчика активных записей;
- регистрация требует ненулевого владельца, порта 1–65535, свободного слота и внутреннего флага допуска;
- один UDP-порт может принадлежать только одному listener’у;
- handle содержит индекс слота и поколение; поколение ограничено 32 битами и не переходит через wrap;
- удалить listener может только владелец; при очистке владельца его записи снимаются, а старые поколения остаются недействительными;
- таблица передаётся backend-операции явно; интерфейс не опубликован в CPL3 syscall dispatch.

## Проверка

- `python -m unittest tests.kernel.test_network_parser -v` — **10/10 PASS**: шесть parser-сценариев и четыре группы listener lifecycle/validation.
- `python tools/host/build.py --out TEMP/stage700-net-endpoints` — **EFI build PASS**, 9 компонентов; EFI SHA-256 `18e5f4e31135fd8d255f728132189b28e9d5064310c10000ced09efdfa843ef9`; образ SHA-256 `73015d961468121cde780d8f31315e77de95a66dbbb6e9ef769845c9783feeaa`.
- QEMU/гостевой запуск, NIC RX/TX, реальные BAR/IRQ, DMA и сетевой трафик не запускались. Тестовый ПК выделен пользователем; USB/флешка не изменялись.

## Границы и следующий шаг

Это серверный kernel primitive для регистрации и владения endpoint’ами, но ещё не работающий сетевой сервер. Следующий этап — bounded очередь входящих UDP datagram’ов с доставкой владельцу и безопасным syscall/IPC интерфейсом. Реальный NIC RX/TX остаётся закрытым до production DMA-контракта DEV-04 и выдачи BAR/IRQ lease; USB пока вне работы.

## Файлы

- `src/kernel/core/platform_network.gsl` — kernel listener registry, 333 строки.
- `tests/kernel/test_network_parser.py` — parser и lifecycle native harness, 225 строк.
- `docs/roadmap/KERNEL_CHECKLIST.md` — актуальный UI-09 статус.
- `docs/roadmap/KERNEL_ROADMAP.md` — краткая сводка этапа, 124 строки.
- `docs/architecture/PLATFORM_DEVICE_INVENTORY.md` — состояние сетевого аппаратного пути, 38 строк.
- `CHANGELOG.md` — запись этапа, 4459 строк.
- `docs/reports/control-center/UI-09-NETWORK-ENDPOINT-700.md` — карточка/отчёт CRM, 9 строк.
- `work/control-center/UI-09-NETWORK-stage.json` — запись этапа для Control Center, 6 строк.

Предэтапный Office Git snapshot: `36944db3d434837c8af89af09951a8ed74675639`.
