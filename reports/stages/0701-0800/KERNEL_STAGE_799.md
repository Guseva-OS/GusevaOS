# Этап 799 — FAIL-06: CPL0 double fault GUSPAN2

**Результат:** PASS для контролируемого #DF (vector 8) в CPL0. FAIL-06 остаётся частичным.

## Резерв и карточка

- Предэтапный Office Git snapshot: `58bf73ec874a23997ec1b5cb1a77f7951fc6d2f0` (`office/backup/stage-snapshots`).
- Карточка Control Center: `FAIL-06-799`.

## Изменения

- Добавлен отдельный `--kernel-panic-df-test`.
- В тестовом образе после установки IDT снимается Present bit у #PF gate; затем CPL0 обращается к неотображённому каноническому адресу `0x00007FFFFFFFF000`. Ошибка доставки #PF приводит к #DF, доставляемому через штатный vector 8/IST path.
- Приёмка проверяет vector/error/CR2 из UART и QMP GUSPAN2, commit, fingerprint, bounded stack и остановку CPU.

## Проверки

- QEMU 11.1.0, q35/TCG, 1 CPU, `-display none`: #DF PASS; GUSPAN2 vector `0x08`, error `0`, CR2 `0x00007FFFFFFFF000`, `VALID002`, snapshot стека 248 байт, CPU halted.
- Fingerprint `a9dc52e9d1d163b6200262e62df3ca246dec393c6b506088f8cfe8c0127aa2a2` совпадает в build report и panic dump.
- EFI 1 577 984 байта, SHA-256 `26ec93c07da7714ff601bc560f508b6db6faad292e89d55794af45fa7b7852ce`; образ 17 825 792 байта, SHA-256 `aed728768882f5dd72c62cc814a6e45dbee2069ecb2151661dbae45c21692674`.
- `python -m unittest tests.kernel.test_panic_dump -q`: 15/15 PASS. `py_compile` затронутых модулей PASS.

## Границы

Проверен один контролируемый сценарий, где #PF gate отсутствует и процессор формирует #DF. Другие причины #DF, все остальные обязательные исключения, x87/SSE и общая K8-регрессия остаются открыты; FAIL-06 не закрыт. Worker verifier отдельно не принят (`charged_pages=24`, ожидалось 14). GUI не запускался.

## Файлы и артефакты

- Изменены: `tools/host/build_impl.py`, `src/kernel/arch/x86_64/exception_codegen.py`, `tests/kernel/test_boot.py`, чек-лист, roadmap, каталог диагностических кодов, `CHANGELOG.md`.
- Созданы: этот отчёт и отчёт Control Center.
- Артефакты сборки и `panic-report.json` находятся в `build/host/windows-x86_64/debug/qemu-x86_64/kernel-panic-df-test/`.
