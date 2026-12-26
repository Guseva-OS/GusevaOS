# Этап 670 — DEV-04: границы адреса VT-d до отображения

**Статус:** PASS для трёх test-only QEMU-профилей и штатных Intel/no-IOMMU/AMD профилей. DEV-04 остаётся частичным.

## Цель

Подтвердить отказ от Intel VT-d register base, если адрес невыровнен, равен нижней запрещённой границе текущей схемы identity mapping или выходит за её 4-ГиБ предел. Отказ должен произойти до UC mapping и до чтения MMIO-регистров. Штатное ACPI-обнаружение не меняется.

## Изменения

- Добавлены QEMU-only варианты `vtd-unaligned-base`, `vtd-low-boundary` и `vtd-4g-boundary`.
- Host acceptance требует тестовый маркер, отсутствие VT-d UC mapping, отказ до чтения VER/CAP/ECAP и независимо обходит активные таблицы страниц.
- Для адресов внутри identity map verifier подтвердил обычный supervisor mapping без PCD+PWT. Адрес `0x100000000` отсутствует в активном отображении.
- Все сценарии оставляют DMA remapping выключенным; тестовая подмена существует только в собранном QEMU-профиле.

## Проверки

- `python -m py_compile tools/host/build_impl.py tools/host/qemu_acceptance.py` — PASS.
- Свежие QEMU 11.1/q35/TCG/UEFI/128 MiB/1 CPU образы: каждый профиль вернул `result=PASS`, 1 компонент, `faults=0`, `live_component_resources=0`.
- `vtd-unaligned-base`: injected base `0xf0000001`; эффективная страница `0xf0000000`, supervisor 2-МиБ leaf, без UC-кодировки; MMIO probe безопасно отказан.
- `vtd-low-boundary`: injected base `0x200000`; supervisor 2-МиБ leaf остался без UC-кодировки; MMIO probe безопасно отказан.
- `vtd-4g-boundary`: injected base `0x100000000`; активного identity mapping по адресу нет; MMIO probe безопасно отказан.
- Свежая штатная сборка прошла Intel, no-IOMMU и AMD профили. Intel read-only probe подтвердил VER/CAP/ECAP; ни один профиль не включил remapping.
- `git diff --check` — PASS.

Команды сборки и пути к машинным результатам приведены в инвентаре артефактов (материал в рабочем архиве).

Предэтапный Office Git snapshot: `b6f13bbb6357f775992c83b5d1f31f1efd0778ae`.

## Границы

Это проверка sanitization и fail-closed поведения в UP/QEMU. Этап не включает настройку VT-d root/context tables, включение translation/remapping, DMA-buffer allocator, K8-регрессию или физическое устройство. DEV-04 не закрывается.
