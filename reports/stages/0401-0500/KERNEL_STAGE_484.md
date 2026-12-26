# Этап 484 — SAFE-04: диапазон верхних адресов Port I/O syscall 21/22

**Статус: целевая CPL3/QEMU-приёмка PASS.** Проверен весь диапазон адресов `U64_MAX−7…U64_MAX` для однобайтового Port I/O. SAFE-04 остаётся открытым.

## Изменение

Проверка этапа 483 расширена с одной крайней точки до восьми последовательных верхних значений аргумента `u64`. Для каждого адреса CPL3-драйвер вызывает syscall 21 (IN) и 22 (OUT) при действующем Port lease. Все 16 адресов находятся вне lease и должны вернуть `IPC_DENIED`; assertion использует отдельный код для каждого смещения и направления. В ядре операции IN/OUT расположены за успешной проверкой `p_device_access`.

Изменён только `src/drivers/platform_device.gsl`. ABI и код ядра не менялись.

## Проверка

- Предэтапный Office Git backup: `d5785a88a99d382fd677d9867b1615edcb08cb7e`, ветка `backup/stage-snapshots`.
- Сборка: `python -X utf8 tools/host/build.py --out TEMP/stage484-port-overflow-range --platform-case ожидание-многих` — PASS.
- QEMU: `python -X utf8 tests/kernel/test_boot.py --build TEMP/stage484-port-overflow-range --timeout 60` — PASS.
- QEMU 11.1.0, q35/TCG, 128 МиБ, 1 CPU. SHA-256 образа: `f2e3c00d42149f8ebdba2602f73aaa1ffcc8afba8bf8a7e4ddb9f03f99a112e5`.
- Оба компонента завершились со статусом 3 и кодом 0; assertions и faults — 0.
- Возвращено 40 страниц; live capabilities, IPC requests, device leases и object references — 0.
- Сохранён `platform-report.json` с подтверждёнными syscall 21/22 и полным resource ledger в `TEMP/stage484-port-overflow-range/`.

## Ограничения

Проверен конечный набор из восьми адресов вне lease, а не все значения `u64`. Результат доказывает отказ по границе полномочия, но не изолирует арифметическую ветку переполнения. Port I/O однобайтовый; полный аудит syscall 21/22, SAFE-04, K8 и SMP не выполнен.

## Файлы этапа

- `src/drivers/platform_device.gsl`: цикл по 8 адресам, по 2 syscall на адрес.
- Созданы номерной отчёт и отчёт Центра разработки.
- Обновлены `CHANGELOG.md`, `docs/roadmap/KERNEL_ROADMAP.md`, `docs/roadmap/KERNEL_CHECKLIST.md`.
