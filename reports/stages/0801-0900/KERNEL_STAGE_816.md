# Этап 816 — DEV-04: bounded включение QI через GSL

**Результат:** PASS для GSL QI enable/QIES и связанных active-map/timeout профилей в Intel VT-d QEMU. Этап подтверждает test-only путь; `DEV-04-660` остаётся `progress`.

## Цель и резерв

- Предэтапный Office Git snapshot: `351895129a3bfba5c3f4f07717ca395a29f8d6ca`.
- Перенести запись GCMD.QIE и bounded ожидание GSTS.QIES из тестового assembly в GSL typed-MMIO action, сохранив прочие GCMD bits и fail-closed поведение.
- Работа выполнялась в канонической папке `<локальная папка>`; графический экран не запускался.

## Реализация

- `dma_qi_включить_ограниченно` проверяет выравнивание/диапазон register base и poll budget `1..1,000,000`.
- До записи действие проверяет GSTS на PPF/ITE/IQE, читает GCMD, добавляет только QIE (`0x04000000`) и сохраняет остальные биты. Затем ограниченно опрашивает GSTS и возвращает успех только при QIES и чистых ошибках. Пустой/слишком большой бюджет и некорректная база отвергаются до MMIO.
- Test path проверяет отрицательные случаи: misaligned base и нулевой budget отклоняются, GCMD.QIE/GSTS.QIES до штатного вызова остаются сброшенными. Проверка readback IQA выполняется после GSL enable.
- Тестовый assembly больше не записывает GCMD и не содержит собственного QIES polling loop; он делегирует enable/status handshaking GSL.

## Проверки

- `python -m unittest tests.compiler.test_ports -v` — **6/6 PASS**.
- `python -m py_compile tools/host/qemu_acceptance.py` — PASS; host acceptance требует отдельный UART-маркер отказа GSL для invalid base/budget.
- Active-map build: `python tools/host/build.py --out work/stage816-gsl-qies --iommu-test vtd-context-gsl-device-tlb-active-map` — PASS; EFI 2 186 240 байт, SHA-256 `b98d5d63e5a5b90db798998191cc209c8e2f3bc9d72691035a22182754b7f934`; image SHA-256 `02c2711a02aaa5c1985995e1105d3e1237199e5d54677c9fd6c53e2288529f08`.
- Active-map headless QEMU: **PASS**, QEMU 11.1.0 q35/TCG/128 MiB; guest GUP1 exit `7301`, IPC pending `0`, observer issues `0`. UART подтвердил отказ invalid base/budget до MMIO, GSL QI enable/QIES и IQA readback, Device-TLB invalidation WAIT и штатное отключение QI.
- Timeout build: `python tools/host/build.py --out work/stage816-gsl-qies/timeout --iommu-test vtd-context-gsl-device-tlb-active-timeout` — PASS; EFI 2 187 264 байта, SHA-256 `70f14bc0a65785e99badb4600ec8066b82965943e6e41da230556739ddeb263e`; image SHA-256 `84eaf679ff4b6c332de99d89b75e5c44590307b0e9eb3a5564eece16cd7a7001`.
- Timeout headless QEMU: **PASS** на том же профиле. UART подтвердил bounded WAIT expiration, quarantine, сохранение context/mapping, запрет teardown/reactivation; guest exit `7301`, IPC pending `0`, observer issues `0`.
- Один первый timeout-profile acceptance с host `--timeout 60` завершился guest IPC timeout `799980`. Без изменения исходников и образа повторный запуск с `--timeout 90` прошёл. Это сохранено как timing-sensitive наблюдение в заметке (материал в рабочем архиве), а не скрыто повторным успешным результатом.
- Инвентарь (материал в рабочем архиве) охватывает 208 файлов и содержит 214 строк с размерами, строками и SHA-256.

## Границы

Проверен только UP Intel VT-d QEMU test path. Специальный сценарий не принуждал железо удерживать QIES в нуле, поэтому истечение именно QIES polling budget не является отдельным гостевым fault-injection результатом; отрицательные base/budget и последующий bounded Device-TLB WAIT timeout подтверждены. Production QI service, реальное устройство/DMA, физический компьютер и K8-регрессия не закрыты.

## Файлы этапа

| Файл | Строк сейчас | Изменение от snapshot | Назначение |
|---|---:|---:|---|
| `src/kernel/core/platform_dma.gsl` | 2052 | +30/−0 | GSL bounded QI enable/QIES action |
| `src/kernel/arch/x86_64/platform_codegen.py` | 4395 | +25/−12 | Test path delegates QIES handshake and checks invalid inputs |
| `tools/host/qemu_acceptance.py` | 6163 | +1/−0 | Requires GSL invalid-base/budget rejection marker |
| `docs/stages/KERNEL_STAGE_816.md` | 46 | новый | Отчёт этапа |
| `docs/reports/control-center/DEV-04-QI-QIES-GSL-MMIO-816.md` | 12 | новый | Сводка карточки Control Center |
| `docs/roadmap/KERNEL_CHECKLIST.md` | 985 | +1/−0 | Текущая точка и пункт этапа |
| `docs/roadmap/KERNEL_ROADMAP.md` | 233 | +1/−0 | Текущая точка и история |
| `CHANGELOG.md` | 5191 | +7/−0 | История разработки |
| `work/stage816-gsl-qies/stage816-artifact-inventory.md` | 214 | новый | 208 local artifacts, bytes/lines/SHA-256 |

