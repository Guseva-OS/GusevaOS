# Этап 795 — FAIL-06: CPL0 #GP в GUSPAN2

**Результат:** PASS для одного аппаратного исключения #GP в CPL0. Тест намеренно загружает недопустимый LDT-селектор в DS; ядро фиксирует GUSPAN2 с vector 13 и точным error code `0xFFFC`. FAIL-06 остаётся частичным.

## Резерв и карточка

- Предэтапный Office Git snapshot: `43ef3d7289509ff042e86311dba5e2d2d428192a` (`office/backup/stage-snapshots`).
- Продолжена карточка Control Center `FAIL-06-KERNEL-PANIC-DUMP-692`; новая карточка не создавалась.

## Изменения

- Добавлен отдельный build-профиль `--kernel-panic-gp-test`; его EFI и диск находятся в `build/host/windows-x86_64/debug/qemu-x86_64/kernel-panic-gp-test/`.
- Panic trigger после настройки IDT выполняет `mov ax, 0xffff; mov ds, ax`, вызывая #GP из CPL0 через штатную IDT/panic path.
- `test_boot.py` проверяет vector 13, exact error `0xFFFC`, поля GUSPAN2 по UART/QMP, commit-маркер, fingerprint, bounded stack и остановку CPU.

## Проверки

- QEMU 11.1.0, q35/TCG, 1 CPU, `-display none`: #GP PASS; GUSPAN2 vector `0x0D`, error `0xFFFC`, CS `0x08`, `VALID002`, снимок стека 248 байт, CPU halted.
- Регрессия на тех же исходниках: CPL0 #UD vector 6/error 0 PASS; software panic reason 255 PASS.
- Общий fingerprint трёх сборок: `1a58cb5b9dd6f176116af3ff8a9d4c8af55ec5637a98de855a1693dac4864f01`. Для #GP: EFI 1,577,984 байта, образ 17,825,792 байта; EFI SHA-256 `40abdbcfac8aafec00883b54fa3592fc26eb0bd34c84975153ab43ab119e718d`, образ SHA-256 `6d2527668ab3c408debee54e62ee27b4fc893469596dc2e84a0e3afa11a4c159`.
- `tests.kernel.test_panic_dump`: 15/15 PASS; `py_compile` трёх затронутых Python-модулей PASS.

## Ограничения

Это контролируемый CPL0 #GP, а не полный набор hardware exceptions. Остались отдельная оценка x87/SSE, отказ/повторный вход panic handler и общая K8-регрессия. Worker verifier отдельно продолжает показывать `charged_pages=24, expected=14`; его сценарий не PASS. Никакой графический экран или Dev Shell не открывался.

## Файлы и артефакты

- Изменены: `src/kernel/arch/x86_64/exception_codegen.py`, `tools/host/build_impl.py`, `tests/kernel/test_boot.py`, `docs/roadmap/KERNEL_CHECKLIST.md`, `docs/roadmap/KERNEL_ROADMAP.md`, `docs/architecture/КОДЫ_ОШИБОК.md`, `CHANGELOG.md`.
- Созданы: этот отчёт и `docs/reports/control-center/FAIL-06-GP-PANIC-795.md`.
- Сборки и QEMU-отчёты сохранены в `build/host/windows-x86_64/debug/qemu-x86_64/`; экранные кадры не просматривались. Отчёт этапа — 31 строка, отчёт Control Center — 10 строк.
