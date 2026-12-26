# Этап 672 — DEV-04: подготовка VT-d context table

**Статус:** PASS для двух QEMU-only сценариев; повторная проверка этапа 671 и штатные Intel/no-IOMMU/AMD профили прошли. DEV-04 остаётся частичным.

## Цель

Подготовить структуры legacy-mode VT-d для PCI bus 0: 4-КиБ root table с одной present root entry, ссылающейся на отдельную 4-КиБ context table из 256 пустых записей. Проверить адреса и байты из памяти гостя. Translation Enable и PCI Bus Master не включать.

Спецификация Intel определяет root table из 256 записей по 16 байт; root entry содержит 4-КиБ-выровненный Context-table Pointer и Present bit, а context table содержит 256 записей устройств/функций. См. [Intel VT-d Architecture Specification, §§3.4.2, 9.1 и 9.3](https://cdrdv2-public.intel.com/774206/vt-directed-io-spec%20.pdf).

## Изменения

- Добавлены QEMU-only режимы `vtd-context-table` и `vtd-context-table-bad-base`.
- Успешный сценарий обнуляет обе страницы, записывает для bus 0 128-битную root entry с `CTP=context_table` и `P=1`, проверяет reserved high qword и readback, затем публикует RTADDR и отправляет SRTP.
- Отрицательный сценарий смещает тестовый context pointer на 1 байт. Ядро отвергает его по alignment до записи RTADDR и SRTP; обе таблицы остаются нулевыми.
- Host acceptance снимает обе страницы QMP `pmemsave`, независимо проверяет границы/выравнивание/неперекрытие, все 4096 байт context table и поля root entry.
- Штатная сборка не включает тестовую процедуру context-table publication.

## Результаты

- `vtd-context-table`: PASS; root table `0x0000000005cec000`, context table `0x0000000005ced000`, root entry bus 0 содержит pointer `0x0000000005ced000` и Present=1; reserved high qword=0; все 256 context entries отсутствуют. QEMU подтвердил RTADDR/SRTP/RTPS; TE=0.
- `vtd-context-table-bad-base`: PASS_SAFE_REJECTION; pointer misaligned на один байт отвергнут до RTADDR/SRTP; root entry не опубликован, обе страницы нулевые.
- Оба целевых профиля: один CPL3-компонент, `faults=0`, `live_component_resources=0`.
- Регрессия этапа 671 повторно прошла: `vtd-root-table` PASS и `vtd-root-table-timeout` PASS.
- Свежий штатный образ прошёл Intel, no-IOMMU и AMD профили; по одному компоненту, faults=0, остаточных ресурсов нет. DMA remapping выключен.
- `python -m py_compile tools/host/build_impl.py tools/host/qemu_acceptance.py src/kernel/arch/x86_64/platform_codegen.py` — PASS; `git diff --check` — PASS.

Команды и контрольные суммы артефактов приведены в инвентаре этапа (материал в рабочем архиве).

Предэтапный Office Git snapshot: `7cbc46284337824dbae8b6959d9a6106fc7e28fb`.

## Границы

Это проверка подготовки и публикации структур; при TE=0 IOMMU не использует root/context entries для DMA-перевода. Context entries устройств и DMA domains не созданы, second-stage page tables отсутствуют, TE/remapping и PCI Bus Master не включались. Этап не доказывает реальную DMA-изоляцию и не закрывает DEV-04.
