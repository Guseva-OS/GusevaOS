# Этап 679 — DEV-04: отказ при несовпадении completion token QI

**Статус этапа: PASS в целевом QEMU-профиле.** DEV-04 остаётся частично выполненной.

## Критерий

Если программная проверка completion token не подтверждает завершение VT-d queued invalidation, ядро не начинает последующий DMA; сначала блокирует устройство, а затем завершает QI только при пустой очереди.

## Реализация и сценарий

Добавлен режим `vtd-dma-edu-qi-bad-completion` (режим сборки 22). QEMU действительно обработал global IOTLB descriptor и WAIT, записав token `0x51490001`. Тестовый профиль затем подменил значение в проверяемой ячейке на `0x51490002`, чтобы проверить отказ программной стороны при неожиданном completion status. Это намеренная тестовая инъекция, а не имитация отказа самого VT-d устройства.

При несовпадении ядро проверило равенство IQH/IQT, выключило PCI Bus Master и QI, проверило QIES=0 и завершило тестовую ветку без запуска post-QI EDU DMA-команд. Проверяющая сторона также подтвердила отсутствие fault-записи в read-only IOVA и сохранность input/target.

## Проверки

- Предэтапный Office Git snapshot этапа 679: `7079cbb2b0623428d9fe68b4e342ca0d816a5778`.
- Сборка режима 22 успешна; QEMU acceptance — **PASS** (QEMU q35/TCG/UEFI, 128 MiB, 1 CPU).
- Отчёт гостя: `QI completion mismatch failed closed; DMA blocked; queue drained`; trace содержит global IOTLB и WAIT status write, и после WAIT не содержит DMA translation; QMP-снимки показывают input `GUSE`, target sentinel `0xdeadbeef`, completion slot с внедрённым `0x51490002`.
- Успешная регрессия режима 21 `vtd-dma-edu-qi` — **PASS** после добавления режима 22.
- EFI SHA-256 режима 22: `de15c6ef20ce657e309fc2cea628d68f9cec2799dcee5b36517e4b3dd1ce5215`; образ SHA-256: `ad0165edd0422a5b281155f6e6c007b3184c206c0bcb01fe905aa33e05bbe953`.
- Артефакты: `TEMP/stage679-vtd-qi-bad-completion/`; перечень — `TEMP/stage679-artifact-inventory.md`.

## Границы

Тест проверяет обработку недостоверного completion token в коде ядра, но не доказывает физическую аппаратную неисправность, реальный timeout, IQE/ITE обработку, production DMA domains/allocator или безопасность иных устройств. DEV-04, полная K8-регрессия и физическое тестирование остаются открытыми.
