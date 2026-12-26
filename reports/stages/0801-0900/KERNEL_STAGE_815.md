# Этап 815 — DEV-04: GSL публикует и проверяет VT-d IQA

**Результат:** PASS для test-only IQA/QI пути в двух Intel VT-d профилях QEMU. Карточка `DEV-04-660` остаётся `progress`: производственная QI-служба и аппаратная приёмка не завершены.

## Цель и резерв

- Предэтапный Office Git snapshot: `7a76f70f39c7b7821e2a6304f68f1a9e46fd3a29`.
- Цель: перенести публикацию QI ring base (IQA, offset `0x90`) в типизированное machine-only GSL MMIO-действие, проверить безопасную границу и сохранить отказ при тайм-ауте.
- Рабочая папка — канонический проект `<локальная папка>`.

## Реализация

- `dma_qi_iqa_опубликовать` проверяет ненулевую выровненную VT-d register base ниже 4 GiB и ненулевой выровненный 4-KiB ring ниже 4 GiB. Затем записывает только фиксированные младший и старший 32-битные IQA-регистры через GSL `mmio_write32`.
- Эксперимент выявил важное ограничение порядка: в проверенном VT-d/QEMU профиле IQA readback становится достоверным после перехода QIES в активное состояние. Поэтому публикация и проверка разделены: bounded wait сначала подтверждает QIES, после чего `dma_qi_iqa_проверить` читает обе половины через GSL и сверяет ring base и нулевую старшую половину. Проверка не ослабляет timeout-путь.
- Host assembly вызывает обе GSL операции; прямой store IQA из тестового assembly удалён. Управление QIES, bounded polling, IQT/WAIT и test-only setup остаются в harness.
- При искусственно подавленной публикации IQT completion bounded WAIT истекает; домен помещается в quarantine, контекст и mapping сохраняются, teardown и повторная активация запрещаются.

## Проверки

- `python -m unittest tests.compiler.test_ports -v` — **6/6 PASS**.
- Normal active-map: `python tools/host/build.py --out work/stage815-gsl-iqa --iommu-test vtd-context-gsl-device-tlb-active-map` — сборка PASS; EFI 2 185 728 байт, SHA-256 `4df235759b2c1975e61f2967c8ab219b070a3fe1a030c501e605acf9786eee26`; образ SHA-256 `fc4d88988902a3c61356e979805637493b8c31c01e503daf0afba7e02dee6280`.
- Normal headless QEMU acceptance — **PASS**, QEMU 11.1.0, q35/TCG, 128 MiB, guest exit `7301`; GUP1 validation/execution успешны, outstanding IPC `0`, observer issues `0`. UART подтвердил обе IQA половины после QIES, Device-TLB descriptor + WAIT, последующую очистку QI и отказ DMA requester.
- Timeout: `python tools/host/build.py --out work/stage815-gsl-iqa/timeout --iommu-test vtd-context-gsl-device-tlb-active-timeout` — сборка PASS; EFI 2 186 752 байта, SHA-256 `13bea631a20d967ec576ceeaaefcc1b0af906e9eacc32abeff6aad3e72a77d3c`; образ SHA-256 `f30e25b46a390b634fdb7a8f9834555febbeac5ed6bac8804b98cd188765f313`.
- Timeout headless QEMU acceptance — **PASS** с теми же версией QEMU, машиной, ускорителем и RAM. UART подтвердил истечение bounded WAIT, quarantine домена, сохранение context/mapping, отсутствие teardown и отказ повторной активации; guest exit `7301`, outstanding IPC `0`, observer issues `0`.
- Полные JSON, UART, build reports и остальные локальные результаты перечислены в инвентаре (материал в рабочем архиве): 206 файлов, 212 строк инвентаря.

## Ограничения

Это подтверждает только специальный однопроцессорный QEMU test path. IQA/QI пока не является производственной службой; discovery/ownership доверенной MMIO-страницы, управление QIES и completion polling пока не перенесены целиком в kernel service. Физические IOMMU/NIC/DMA, SMP и общая K8-регрессия этим этапом не подтверждены. Графическая часть не проверялась.

## Файлы этапа

| Файл | Строк сейчас | Изменение от snapshot | Назначение |
|---|---:|---:|---|
| `src/kernel/core/platform_dma.gsl` | 2022 | +30/−0 | GSL IQA публикация и проверка после QIES |
| `src/kernel/arch/x86_64/platform_codegen.py` | 4382 | +15/−11 | Вызов GSL publish/verify в QEMU test path |
| `docs/stages/KERNEL_STAGE_815.md` | 43 | новый | Отчёт этапа |
| `docs/reports/control-center/DEV-04-QI-IQA-GSL-MMIO-815.md` | 12 | новый | Сводка карточки Control Center |
| `docs/roadmap/KERNEL_CHECKLIST.md` | 984 | +1/−0 | Текущая точка и пункт этапа |
| `docs/roadmap/KERNEL_ROADMAP.md` | 232 | +1/−0 | Текущая точка и история |
| `CHANGELOG.md` | 5184 | +6/−0 | Запись релизной истории |
| `work/stage815-gsl-iqa/stage815-artifact-inventory.md` | 212 | новый | Размеры, строки и SHA-256 локальных артефактов |

