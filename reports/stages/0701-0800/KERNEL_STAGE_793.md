# Этап 793 — FAIL-06: software panic из CPL0 syscall dispatch

**Результат:** PASS для одной реальной ветви GSL-диспетчера: вызов `int 0x80` из CPL0 отвергнут проверкой границы CPL3, после чего сформирован GUSPAN2 с кодом 255. FAIL-06 остаётся частичным.

## Резерв и карточка

- Предэтапный Office Git snapshot: `709743ae17dedcbcb1b8208ccab6e1edf0ac7e8e` (`office/backup/stage-snapshots`).
- Использована карточка Control Center `FAIL-06-KERNEL-PANIC-DUMP-692`, без создания дубликата.

## Изменения

- Добавлен отдельный build-профиль `--kernel-panic-software-gate-test`; тестовая ассемблерная точка входит через настоящий `process_syscall_entry`, который вызывает GSL `process_dispatch`.
- Для отказа из CPL0 GSL пишет диагностическую строку `PANIC: syscall outside CPL3`, затем вызывает существующий `kernel_panic(255, ...)`.
- QEMU-верификатор распознаёт профиль и проверяет, что его UART-отчёт сохраняет точное имя режима.
- Проверка аппаратного `#UD` скорректирована под текущий формат: GUSPAN2, номер вектора и остановка `PANIC: halted`.

## Проверки

- Свежая сборка профиля software-gate с reason 255 — PASS; EFI 1,576,960 байт, диск 17,825,792 байта.
- Headless QEMU через UART/QMP — PASS. Последовательность включает `PROCESS: entering ring 3`, CPL0-диагностику и GUSPAN2; запись содержит `CS=0x8`, source `software`, reason `0xFF`, `CR2=0`, `entry_frame=0`, `VALID002`, fingerprint `faeb3ec0d6d368993345b322021a34497ca2310f49cbbf3ae567b591500aa98c`, снимок стека 512 байт; CPU остановлен.
- Аппаратный `#UD` regression в headless QEMU — PASS после синхронизации ожидаемых UART-маркеров с GUSPAN2.
- 15 тестов `tests.kernel.test_panic_dump` — PASS; `py_compile` трёх изменённых Python-файлов — PASS.

## Границы результата

Доказана одна ветвь reason 255 через реальный CPL0 syscall dispatch. Это не доказывает остальные software panic call sites, все исключения, сохранение x87/SSE, отказ или повторный вход panic handler и общую K8-регрессию. FAIL-06 остаётся частичным и открытым.

## Файлы и артефакты

- Изменены: `src/kernel/core/kernel.gsl`, `src/kernel/arch/x86_64/process_codegen.py`, `tools/host/build_impl.py`, `tests/kernel/test_boot.py`, `docs/roadmap/KERNEL_CHECKLIST.md`, `docs/roadmap/KERNEL_ROADMAP.md`, `CHANGELOG.md`.
- Созданы: `docs/stages/KERNEL_STAGE_793.md`, `docs/reports/control-center/FAIL-06-SOFTWARE-PANIC-CPL0-DISPATCH-793.md`.
- Сборка и UART/QMP-отчёт: `build/host/windows-x86_64/debug/qemu-x86_64/kernel-panic-software-gate-test-reason-255/`.
- QEMU выполнялся headless; графический стенд и интерфейс рабочего стола не запускались.
