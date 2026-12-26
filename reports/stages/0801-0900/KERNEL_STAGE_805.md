# Этап 805 — DEV-04: общий GSL-исход для QI WAIT

**Результат:** PASS для нативной классификации и двух test-only guest-профилей. DEV-04 остаётся частичным и открытым.

## Задача и резерв

- Карточка Control Center: `DEV-04-660`.
- Предэтапный snapshot Office Git: `9d9a6912288e5dbe618e162a441854c5f2506eb6`, ветка `office/backup/stage-snapshots`.
- Цель: вынести решение о результате QI WAIT в общий GSL action и использовать один исход для успеха и fail-closed timeout/error.

## Реализация

- Добавлен `dma_qi_завершение_проверить`: проверяет выравнивание и диапазон IQH/IQT, ожидаемый и фактический completion token, FSTS, активность домена и владельца.
- Возвращает `1` для продолжающегося ожидания, `2` для согласованного завершения, `3` после карантина при тайм-ауте или FSTS.IQE/ITE; `0` означает неверный аргумент/владельца без изменения состояния.
- Если completion согласован, он выигрывает на последнем ограниченном опросе. При timeout/IQE/ITE домен переводится в односторонний карантин; контекст и DMA-отображения остаются закреплены.
- QEMU test-only mode 40 использует action на успешном Device-TLB WAIT; mode 44 использует его на withheld-IQT timeout. Это общая GSL-политика, но не production QI ring/MMIO runtime.

## Проверки

- `python -m py_compile src/kernel/arch/x86_64/platform_codegen.py tests/kernel/test_platform.py` — PASS.
- `python -m unittest tests.kernel.test_platform.PlatformTests.test_dma_domain_lifecycle -v` — PASS. Проверены pending, complete, timeout, IQE, неверный владелец, неверное выравнивание, неизменность состояния на pending/complete/отказе и однократный карантин.
- Свежая сборка `vtd-context-gsl-device-tlb-active-map`: PASS; QEMU 11.1.0 q35/TCG, 128 МиБ, 1 CPU, headless. Mode 40 прошёл success-ветку GSL classifier. Image SHA-256 `7b483cb2e8d61732e590699ff750689b14bc9c46da834df3114acb54df3fc611`; EFI 2 182 656 B, SHA-256 `3839bd917a88e752978ba6897c5e8d4b0e10304be2ad384bc5b695ac30482e2f`.
- Свежая сборка `vtd-context-gsl-device-tlb-active-timeout`: PASS; та же конфигурация QEMU. Mode 44 прошёл timeout/quarantine-ветку того же GSL action; контекст/mapping сохранены, teardown не выполнялся, повторная активация и serializer отклонены. Image SHA-256 `6380022adcb5d1105ba51ae6f674aeabbc66f1bb0dd73e6198f3ecdc5f3219f8`; EFI 2 183 680 B, SHA-256 `60e4a3851da0bbf63e07c72530a963cd46d58ef4d33cf2840358840b16f82056`.

## Границы

- Оба гостевых профиля тестовые. Mode 44 намеренно удерживает IQT; это не аппаратный или QEMU-индуцированный ITE/timeout.
- Новый GSL classifier пока вызывается из test-only platform profiles. Этап не реализует production QI ring/MMIO service, не доказывает работу на физическом IOMMU/NIC, реальную DMA, K8-регрессию или физическую приёмку.
- GUI и экранные кадры не запускались и не оценивались. DEV-04 не закрывать.

## Изменённые и созданные файлы

Изменения относительно предэтапного snapshot:

- `src/kernel/core/platform_dma.gsl` — общий GSL классификатор результата и карантина; +38/−0 строк относительно snapshot (файл в snapshot уже присутствовал).
- `src/kernel/arch/x86_64/platform_codegen.py` — передача фактического результата QI в GSL action для mode 40/44; +42/−4 строки.
- `tests/kernel/test_platform.py` — проверки состояний QI и linker stub для no-entry unit DLL; +23/−5 строк.
- `docs/roadmap/KERNEL_CHECKLIST.md` — сводка, отметка этапа и история DEV-04; +3/−2 строки.
- `docs/roadmap/KERNEL_ROADMAP.md` — текущая точка и история этапа; +3/−1 строка.
- `CHANGELOG.md` — запись этапа; +7/−0 строк.
- `docs/stages/KERNEL_STAGE_805.md` — этот отчёт; 43 строки.
- `docs/reports/control-center/DEV-04-QI-RESULT-805.md` — краткая запись карточки; 13 строк.

Ключевые артефакты timeout-профиля `work/stage805-qiwait-timeout-final/`: `build-report.json` (29 696 B), `boot.log` (30 544 B), `iommu-discovery-intel-report.json` (2 933 B), QI queue (4 096 B), completion (4 B), domain registry (16 384 B), output sentinel (16 B), QI trace (5 919 B), QI events (496 B). Успешный профиль находится в `work/stage805-qiwait-success/`; его build report — 29 692 B, boot log — 30 796 B, QI trace — 6 878 B, events — 496 B.
