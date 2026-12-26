# Этап 798 — FAIL-06: CPL0 divide error GUSPAN2

**Результат:** PASS для аппаратного divide error (#DE) в CPL0 через штатный IDT/panic path. FAIL-06 остаётся частичным.

## Резерв и карточка

- Предэтапный Office Git snapshot: `25c462f1c8091b51a9c240a4b78e1dd9398daf17` (`office/backup/stage-snapshots`).
- Отдельная карточка Control Center: `FAIL-06-798`.

## Изменения

- Добавлен изолированный build-профиль `--kernel-panic-de-test`.
- После установки IDT тестовый путь выполняет деление на ноль (`div ecx` при `ecx=0`), вызывая #DE в CPL0.
- Приёмка проверяет vector/error/CR2, GUSPAN2 `VALID002`, fingerprint, stack snapshot и остановку CPU.

## Проверки

- QEMU 11.1.0, q35/TCG, 1 CPU, `-display none`: #DE PASS; vector `0`, error `0`, CR2 `0`, stack snapshot 248 байт, CPU halted.
- На общем fingerprint `2991108a9df4ce5cd1d76aad24e07d06a9154c2cfa91e2c0112fc0869ba9196c` повторно PASS профили #UD (vector 6), #GP (13/error `0xFFFC`), #PF (14/error 0/CR2 `0x00007FFFFFFFF000`) и NMI reentry; два снимка GUSPAN2 совпали 832/832 байта.
- EFI 1 577 984 байта, SHA-256 `60f55a285ea6ddff6e12c6e3a48c77840afb56dfc11e995f6dd718641c6f9f62`; образ 17 825 792 байта, SHA-256 `bbf8da99fce3dfd100c4d1ed29e2879141dc7b56672b8b8c23095a098d36c435`.
- `python -m unittest tests.kernel.test_panic_dump -q`: 15/15 PASS. `py_compile` трёх затронутых модулей PASS.

## Границы

Проверен один контролируемый #DE. Остальные обязательные исключения, x87/SSE и общая K8-регрессия остаются открыты; FAIL-06 не закрывается. Worker verifier отдельно не принят (`charged_pages=24`, ожидалось 14). GUI не запускался.

## Файлы и артефакты

- Изменены: `tools/host/build_impl.py`, `src/kernel/arch/x86_64/exception_codegen.py`, `tests/kernel/test_boot.py`, чек-лист, roadmap, каталог диагностических кодов, `CHANGELOG.md`.
- Созданы: этот отчёт и отчёт Control Center.
- Артефакты находятся в `build/host/windows-x86_64/debug/qemu-x86_64/kernel-panic-de-test/`.
