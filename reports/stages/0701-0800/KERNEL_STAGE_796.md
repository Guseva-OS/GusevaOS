# Этап 796 — FAIL-06: повторный вход panic handler

**Результат:** PASS для одного сценария повторного входа после завершённой аппаратной panic-записи. FAIL-06 остаётся частичным.

## Резерв и карточка

- Предэтапный Office Git snapshot: `162b2d211422ed3a17fd9466ed784f7bd468e72a` (`office/backup/stage-snapshots`).
- Продолжена карточка FAIL-06 в Control Center; отдельный пункт плана не закрыт.

## Изменения

- Добавлен отдельный build-профиль `--kernel-panic-reentry-test`.
- Panic handler при повторном входе на CPL0 выводит адрес сохранённой записи через debugcon и останавливает CPU, не переписывая дамп.
- Приёмка сначала извлекает штатный 832-байтовый GUSPAN2, затем подаёт NMI через QMP, сверяет сообщённый адрес и извлекает запись повторно.
- Проверка сравнивает два бинарных снимка целиком; тестовая инъекция второго `ud2` после commit удалена.

## Проверки

- QEMU 11.1.0, q35/TCG, 1 CPU, `-display none`: профиль reentry PASS; после NMI marker совпал с адресом дампа, `panic-record.bin` и `panic-record-after-reentry.bin` идентичны, 832/832 байта; CPU остался в `HLT`.
- Контрольные headless QEMU профили CPL0 #UD и #GP повторно PASS на том же fingerprint `c767c0c5171de78c5af95bea1c2d3b9d54c9f7f7ea0ae9ecaccfc459a18f7f45`.
- EFI 1 577 984 байта, SHA-256 `cb35edc6d1350d4caf3f217aedcb93ccf08ac19d9f725f46becace1d256cced3`; образ 17 825 792 байта, SHA-256 `88c1e5ad547d05988ce6f4bc2de550df7b3f766d9e680b0e7aa9e107a86a9d7c`.
- `python -m unittest tests.kernel.test_panic_dump -q`: 15/15 PASS. `py_compile` затронутых модулей PASS.

## Границы

Это подтверждает блокировку повторного входа для поданного NMI после commit. Полный набор аппаратных исключений, x87/SSE и общая K8-регрессия не проверены; FAIL-06 остаётся открытым. Worker verifier отдельно не принят (`charged_pages=24`, ожидалось 14). GUI не запускался.

## Файлы и артефакты

- Изменены: `src/kernel/arch/x86_64/exception_codegen.py`, `tests/kernel/test_boot.py`, `docs/roadmap/KERNEL_CHECKLIST.md`, `docs/roadmap/KERNEL_ROADMAP.md`, `docs/architecture/КОДЫ_ОШИБОК.md`, `CHANGELOG.md`.
- Созданы: этот отчёт и отчёт Control Center.
- Артефакты сборки, QEMU report и обе бинарные записи находятся в `build/host/windows-x86_64/debug/qemu-x86_64/kernel-panic-reentry-test/`.
