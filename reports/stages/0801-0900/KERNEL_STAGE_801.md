# Этап 801 — FAIL-06: CPL0 debug exception (#DB) через trap flag

**Результат:** PASS для контролируемого single-step #DB в CPL0; FAIL-06 остаётся частичным.

## Резерв и карточка

- Предэтапный Office Git snapshot: `5d486914a52fe3822ff4a64e5cb85e04bb9e74bf` (`office/backup/stage-snapshots`).
- Карточка Control Center: `FAIL-06-801`.

## Изменения

- Добавлен test-only профиль `--kernel-panic-db-test`, отдельный от штатной сборки.
- Триггер выставляет TF в RFLAGS и выполняет `NOP`; процессор генерирует #DB (vector 1), который проходит общий IDT/exception/panic путь.
- Host-приёмка проверяет vector/error, GUSPAN2 `VALID002`, совпадение fingerprint, ограниченный стек и остановку CPU.

## Проверки

- QEMU 11.1.0, q35/TCG, 1 CPU, headless: #DB PASS, vector 1, error 0, CR2 0, snapshot стека 248 байт, CPU halted.
- Fingerprint `5b71f803ef958e1e465db33fed07f1e0fbaf7e917fda764543a8217a6047d76d` совпал между build report и panic record.
- На одном fingerprint PASS семь целевых QEMU-профилей: #UD (6), #GP (13), #PF (14), #DE (0), #DF (8), #BP (3), #DB (1).
- `python -m unittest tests.kernel.test_panic_dump -q`: 15/15 PASS; `py_compile` затронутых модулей PASS.
- EFI 1 577 984 байта, SHA-256 `1b6a79281ff83cc3baf8538a4408bb2605f792471bc827a8f3081cb3fce876ff`; образ 17 825 792 байта, SHA-256 `77ce267ecb192cbab69873b91e7b3c98019df2a53c92cdae5e5f854e8af499dd`.

## Границы

Подтверждён один способ получить #DB — single-step через TF. Другие debug conditions и обязательные исключения, x87/SSE и общая K8-регрессия остаются открыты; FAIL-06 не закрыт. Worker verifier остаётся несогласованным (`charged_pages=24`, ожидалось 14). GUI не запускался.

## Файлы и артефакты

- Изменены: `tools/host/build_impl.py`, `src/kernel/arch/x86_64/exception_codegen.py`, `tests/kernel/test_boot.py`, checklist, roadmap, каталог диагностических кодов, `CHANGELOG.md`.
- Созданы: этот отчёт и отчёт Control Center.
- QEMU-артефакты и `panic-report.json`: `build/host/windows-x86_64/debug/qemu-x86_64/kernel-panic-db-test/`.
