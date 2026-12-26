# Этап 802 — FAIL-06: согласование worker page ledger и host acceptance

**Результат:** PASS для worker QEMU-профиля и проверки учёта освобождения страниц; FAIL-06 остаётся частичным.

## Резерв и карточка

- Предэтапный Office Git snapshot: `01fd7f4c33e1ad3828abecf8c6f0550a9d3185c0` (`office/backup/stage-snapshots`).
- Карточка Control Center: `FAIL-06-802`.

## Причина и исправление

- Stage 299 acceptance ожидал 14 освобождённых страниц на worker, но актуальный гостевой ledger для каждого слота показывает 25 выделенных и 25 освобождённых страниц. Устаревшая host-приёмка сравнивала разные поколения контракта.
- Обновлён verifier: он проверяет `allocated=25`, `released=25` на каждый активный слот, нули для неиспользуемых слотов и сумму `25 × число workers`; текст диагностики теперь соответствует `charged_pages=24`.
- В QEMU acceptance профиль `workers` подключён к сверке runtime PMM bitmap, поскольку снимок содержит четыре runtime-страницы: baseline PMM live page, PCI NIC registry, network runtime registry и network interface registry.

## Проверки

- Свежая сборка `work/stage802-workers-final`: PASS; source manifest `8bbfa4e4b31aff0afd4fc78afb2f4f2242878a645138cc613242c4a2c9876d63`.
- `tests/kernel/test_boot.py --build work/stage802-workers-final --timeout 90`: PASS.
- `tools/host/qemu_acceptance.py --build work/stage802-workers-final --timeout 90`: PASS; QEMU 11.1.0, q35/TCG, 1 CPU, headless.
- Worker report: 3 компонента, 3 запуска и 3 завершения; освобождено 75 страниц (25 на компонент), `faults=0`, активных component resources/capabilities/requests/device leases/object references — 0; `workers_release_ledger=PASS`.
- PMM: 18 872 страницы всего, 18 868 свободны, 4 runtime-страницы заняты; runtime allocations и bitmap сверены с UEFI map.
- Соседний профиль `--kernel-panic-db-test` повторно прошёл на текущем дереве: #DB vector 1/error 0, GUSPAN2 `VALID002`, CPU halted. Это проверка panic-соседнего режима, не общая K8-регрессия.
- `py_compile` для `tools/host/platform_check.py` и `tools/host/qemu_acceptance.py`: PASS.

## Границы

Профили `fault` и `focus-owner-fault` не завершились через текущий headless harness и не засчитаны как PASS этого этапа. Общая K8-регрессия, x87/SSE и оставшиеся обязательные исключения FAIL-06 открыты. Никакой графический стенд не запускался.

## Артефакты

- Worker: `work/stage802-workers-final/` (`boot.log`, `platform-report.json`, `pmm-report.json`, `build-report.json`). EFI — 1 595 392 байта; disk image — 17 825 792 байта.
- Panic regression: `work/stage802-db-regression/` (`boot.log`, `panic-report.json`, `panic-record.bin`).
- Изменены host acceptance в `tools/host/platform_check.py` и `tools/host/qemu_acceptance.py`; создан этот отчёт и отчёт Control Center; обновлены checklist, roadmap и CHANGELOG.
