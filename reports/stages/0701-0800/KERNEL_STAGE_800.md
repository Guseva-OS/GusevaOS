# Этап 800 — FAIL-06: CPL0 breakpoint exception (#BP) в GUSPAN2

**Результат:** PASS для контролируемого `INT3` в CPL0; FAIL-06 остаётся частичным.

## Резерв и карточка

- Предэтапный Office Git snapshot: `ff4bee82f4aeee985e8a6a067edef6fa3fa584cf` (`office/backup/stage-snapshots`).
- Карточка Control Center: `FAIL-06-800`.

## Изменения

- Добавлен профиль сборки `--kernel-panic-bp-test`.
- В test-only CPL0-триггере выполняется реальная инструкция `INT3`; она проходит общий IDT/exception/panic путь. В штатную загрузку и поведение рабочего стола профиль не включён.
- Host-приёмка проверяет vector 3, error code, GUSPAN2 `VALID002`, fingerprint, ограниченный снимок стека и остановку CPU.

## Проверки

- QEMU 11.1.0, q35/TCG, 1 CPU, headless: `#BP` PASS; GUSPAN2 vector `3`, error `0`, CR2 `0`, commit `VALID002`, snapshot стека 248 байт, CPU halted.
- Fingerprint `5802a209f8477db6d74891c78ffe1beec6a2eed204c88f1d37b6897029783be0` совпал в build report и panic record.
- На том же fingerprint целевые QEMU-профили `#UD` (6), `#GP` (13), `#PF` (14), `#DE` (0), `#DF` (8) и `#BP` (3) прошли.
- `python -m unittest tests.kernel.test_panic_dump -q`: 15/15 PASS; `py_compile` затронутых модулей PASS.
- EFI 1 577 984 байта, SHA-256 `78365cecd63ce6fa8e1e32742e87358e600db696bbf05e44362d3fd92c19c977`; образ 17 825 792 байта, SHA-256 `49ba5fc5d9601393994e4b76f36dd45219fe7810d60785e44e8b2ee1f9bad8ab`.

## Границы

Проверен один CPL0 `INT3` и общий panic-record путь. Это не закрывает полный перечень обязательных исключений, x87/SSE и общую K8-регрессию; FAIL-06 остаётся частичным. Worker verifier по-прежнему расходится (`charged_pages=24`, ожидалось 14). GUI не запускался.

## Файлы и артефакты

- Изменены: `tools/host/build_impl.py`, `src/kernel/arch/x86_64/exception_codegen.py`, `tests/kernel/test_boot.py`, checklist, roadmap, каталог диагностических кодов, `CHANGELOG.md`.
- Созданы: этот отчёт и отчёт Control Center.
- QEMU-артефакты и `panic-report.json`: `build/host/windows-x86_64/debug/qemu-x86_64/kernel-panic-bp-test/`.
