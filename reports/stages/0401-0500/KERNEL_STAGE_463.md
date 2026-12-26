# Этап 463 — SAFE-04: отказ PMM при создании map-метаданных syscall 35

**Результат:** целевая свежая сборка и CPL3/QEMU-приёмка — PASS; Codex принял этап по приведённым критериям. SAFE-04 в целом остаётся открытым.

## Цель

Проверить отказ первого выделения страницы map-метаданных syscall 35, когда `map_slot` переходит на индекс 256 (`map_index=1`). Отказ не должен менять PTE/PDE, счётчики страниц или свободных кадров. После него должны пройти retry, zero-fill, запись/чтение и освобождение.

## Изменение сценария

Два CPL3-исполнителя сначала создают отображения до границы map-метаданных. В обоих случаях тест сделал 237 успешных отображений и получил `IPC_EMPTY` на следующем вызове при `map_slot=256`, `map_index=1`. В точке отказа map-страница отсутствовала; bitmap и reverse-метаданные оставались доступны. PTE и PDE не изменились, число страниц осталось 279, свободные кадры не изменились, счётчик PMM allocation failures увеличился ровно на один.

Затем каждый исполнитель успешно повторил syscall 35 по динамическому адресу `34361790464`, проверил нулевое заполнение и сигнатуру `463463`, освободил новую страницу и все 237 страниц prefill. Финальный page usage вернулся к исходному плюс одну сохранённую страницу map-метаданных. Остаточные faults, registry references и device leases — 0.

## Проверки

- Сборка: `python -X utf8 tools/host/build.py --platform-case scheduler-latency --out TEMP/stage463-safe04-map-meta-pmm-fail` — PASS.
- QEMU: `python -X utf8 tools/host/qemu_acceptance.py --build TEMP/stage463-safe04-map-meta-pmm-fail --timeout 240` — PASS.
- Профиль: QEMU 11.1, q35/TCG, 128 МиБ, 1 CPU; два CPL3-компонента.
- Образ SHA-256: `e5b7c1f4c07e08c6cd661c96c276ba3357c1e8b680b89f8d4bdf0219a282c297`; EFI SHA-256: `bef6b9c7d188175303ad8275eb9cb20b7401c2415e56a93b6c5c727d49ea97a5`.
- `platform-report.json`: Stage 463 fields show both owners, `map_index=1`, no partial state change, successful retry/release, and `faults=0`.

## Границы

Это адресная проверка одного CPU и одного QEMU-профиля. Она не закрывает SAFE-04 целиком, SMP, полную регрессию K8 или физическое оборудование. ABI не менялся.

Предэтапный резерв Office Git: `b9114bf743564e9fa8fb96ecdd0c3c972da414ef`.
