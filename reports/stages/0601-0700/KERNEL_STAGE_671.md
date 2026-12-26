# Этап 671 — DEV-04: публикация VT-d root table без включения remapping

**Статус:** PASS для двух QEMU-only сценариев и трёх штатных профилей. DEV-04 остаётся частичным.

## Цель

Проверить ограниченный первый шаг настройки Intel VT-d: выровнять и обнулить root-entry table, записать RTADDR, запросить SRTP и проверить GSTS.RTPS. Translation Enable и DMA remapping не включаются; PCI Bus Master остаётся отключённым.

## Изменения

- Добавлены тестовые режимы `vtd-root-table` и `vtd-root-table-timeout` только для отдельного QEMU-образа.
- Тестовая процедура проверяет Intel VT-d unit, исходные TE/RTPS, 4-КиБ выравнивание и адрес root table ниже 4 ГиБ; обнуляет 4096 байт; записывает и читает обратно RTADDR.
- Успешный режим отправляет SRTP и ограниченно ждёт RTPS, всё время проверяя, что TE остаётся выключенным. Отрицательный режим намеренно не отправляет SRTP и проверяет ограниченный отказ при RTPS=0.
- Host acceptance через QMP снимает root table из памяти гостя и требует, чтобы все 4096 байт были нулевыми, а адрес полностью находился внутри образа ядра.
- Обычная сборка не содержит тестовую публикацию root table.

## Результаты

- `vtd-root-table`: PASS; RTADDR `0x0000000005cee000`, SRTP=1, RTPS=1, TE=0; 256 root entries, все нулевые. QEMU принял указатель таблицы.
- `vtd-root-table-timeout`: PASS_SAFE_TIMEOUT; RTADDR записан и проверен, SRTP намеренно не отправлялся, RTPS=0 и TE=0; машина продолжила работу.
- На обоих целевых профилях: один CPL3-компонент, `faults=0`, `live_component_resources=0`.
- Свежий штатный образ прошёл Intel, no-IOMMU и AMD профили: PASS, по одному компоненту, без fault и утечек. DMA remapping выключен.
- `python -m py_compile tools/host/build_impl.py tools/host/qemu_acceptance.py src/kernel/arch/x86_64/platform_codegen.py` — PASS; `git diff --check` — PASS.

Команды сборки и пути к машинным результатам приведены в инвентаре артефактов (материал в рабочем архиве).

Предэтапный Office Git snapshot: `2b270598fa94127bdf106434685be037bdd34fa0`.

## Границы

Это проверка публикации пустой root table на одном QEMU VT-d устройстве. Она не создаёт context tables или DMA-домены, не включает GCMD.TE, не включает PCI Bus Master, не реализует DMA-buffer allocator и не заменяет физическую проверку или общую регрессию K8. DEV-04 не закрывается.
