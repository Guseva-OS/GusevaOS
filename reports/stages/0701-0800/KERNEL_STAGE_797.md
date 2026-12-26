# Этап 797 — FAIL-06: CPL0 page fault в GUSPAN2

**Результат:** PASS для одного аппаратного CPL0 #PF на каноническом неотображённом адресе. FAIL-06 остаётся частичным.

## Резерв и карточка

- Предэтапный Office Git snapshot: `5efdba50b02411c522c8fbb7e401b456ffa61699` (`office/backup/stage-snapshots`).
- Продолжена отдельная карточка Control Center `FAIL-06-797`.

## Изменения

- Добавлен изолированный build-профиль `--kernel-panic-pf-test`.
- После настройки IDT тестовый CPL0 путь читает `0x00007FFFFFFFF000`, что вызывает #PF в выбранном QEMU/UEFI окружении.
- `test_boot.py` проверяет vector 14, error 0, CR2, поля дампа, fingerprint, границы стека, `VALID002` и остановку CPU.

## Проверки

- QEMU 11.1.0, q35/TCG, 1 CPU, `-display none`: #PF PASS; GUSPAN2 vector `0x0E`, error `0`, CR2 `0x00007FFFFFFFF000`, stack snapshot 248 байт, CPU halted.
- На том же fingerprint `db90b0c033961378e7dcd1a2afedf15741d2aff716d355f2eca5069262727fc4` повторно PASS: CPL0 #UD, #GP и panic-reentry/NMI с неизменным 832-байтовым дампом.
- EFI 1 577 984 байта, SHA-256 `9c7645752a2277ad51334d03658a5f1cdcca2d086aec5f188d7145f9ae91c19f`; образ 17 825 792 байта, SHA-256 `1be33d8cfe7c0f48cbdfab7a450e6214b338aef8d437a175079ea6582d3da2ac`.
- `python -m unittest tests.kernel.test_panic_dump -q`: 15/15 PASS. `py_compile` трёх затронутых модулей PASS.

## Границы

Проверен один контролируемый CPL0 #PF с error 0 и конкретным CR2. Это не полный набор page-fault кодов и не общая K8-регрессия; x87/SSE и другие обязательные исключения остаются открыты. Worker verifier отдельно не принят (`charged_pages=24`, ожидалось 14). GUI не запускался.

## Файлы и артефакты

- Изменены: `tools/host/build_impl.py`, `src/kernel/arch/x86_64/exception_codegen.py`, `tests/kernel/test_boot.py`, чек-лист, roadmap, каталог диагностических кодов и `CHANGELOG.md`.
- Созданы: этот отчёт и отчёт Control Center.
- Артефакты сборки и `panic-report.json` находятся в `build/host/windows-x86_64/debug/qemu-x86_64/kernel-panic-pf-test/`.
