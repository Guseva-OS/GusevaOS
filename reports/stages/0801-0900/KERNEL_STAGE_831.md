# Этап 831 — DEV-04: гостевой отказ переполненного диапазона DMA-реестра

**Результат:** PASS для отдельной QEMU-проверки переполнения адресного диапазона в Intel q35/TCG. Карточка `DEV-04-660` остаётся в работе.

## Резерв и изменение

- До правок создан и проверен Office Git snapshot `0c80bd0ad9c8ffd32089db3e0478b04642dfbf03` (`office/backup/stage-snapshots`).
- В профиль `vtd-context-gsl-device-tlb-active-map` добавлена гостевая проверка диапазона state, начинающегося с `0xfffffffffffffff8` и имеющего длину 16 КиБ. После отказа проверяются сохранность IQT, двух QI-дескрипторов и completion-слова; затем тест продолжает штатную Device-TLB + WAIT транзакцию.
- QEMU acceptance теперь требует отдельный гостевой PASS-маркер и записывает результат `overflowing_state_range_rejected_before_dereference`.

## Проверки

- `python -m py_compile src/kernel/arch/x86_64/platform_codegen.py tools/host/qemu_acceptance.py` — PASS.
- Свежая сборка `python tools/host/build.py --out work/stage831-dma-state-overflow/qemu-active-map --iommu-test vtd-context-gsl-device-tlb-active-map` — PASS.
- Intel q35/TCG headless QEMU acceptance — PASS. UART подтвердил отказ переполненного диапазона без мутации QI-состояния, затем обычный Device-TLB descriptor + WAIT, `TE=1`, `QIES=1`, ITE/IQE clear. Машинный отчёт выставил `overflowing_state_range_rejected_before_dereference: true`.
- Новый отказной путь выполнен в госте; это не физическое VT-d/DMA испытание.

## Границы результата

Подэтап проверяет один overflow-сценарий в сериализованном однопроцессорном test/bootstrap профиле. Он не закрывает DEV-04: production QI, физическая DMA/NIC, SMP и полная K8-регрессия остаются вне подтверждения. Dev Shell, графическая оболочка и визуальный стенд не запускались.

## Файлы и доказательства

- Исходники: `src/kernel/arch/x86_64/platform_codegen.py`, `tools/host/qemu_acceptance.py`.
- Проверка: build/QEMU логи, UART, QEMU trace, снимок QI queue/completion и machine report находятся в `work/stage831-dma-state-overflow/`.
- Отчёт Control Center: DEV-04-DMA-STATE-OVERFLOW-831 (материал в рабочем архиве). Точные размеры, SHA-256 и перечень файлов — в инвентаре этапа (материал в рабочем архиве).
