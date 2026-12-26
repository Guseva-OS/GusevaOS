# Этап 794 — FAIL-06: отказ публикации компонента

**Результат:** PASS в ограниченном сценарии: реальный caller `process_create` получил отказ `component_commit`, вызвал software panic 254 и сформировал GUSPAN2. Пункт FAIL-06 остаётся частичным.

## Резерв и карточка

- Предэтапный Office Git snapshot: `a685d7bd8317ac6812c50a18f8274b694425783f` (`office/backup/stage-snapshots`).
- Продолжена существующая карточка Control Center `FAIL-06-KERNEL-PANIC-DUMP-692`, без дубля.

## Изменения

- Добавлен CLI-профиль `--kernel-panic-commit-test`, собирающий отдельный образ и помечающий его в build report.
- В fault-профиле 11 QEMU-тест перед `component_commit` переводит ожидающую запись lifecycle в состояние retired. Затем вызывается настоящая GSL-функция `component_commit`; отказ проходит исходную ветвь `process_create` и `kernel_panic(254, ...)`.
- QEMU-верификатор требует marker инъекции и отказа caller, проверяет software GUSPAN2 reason 254 и сохраняет правильное имя профиля в отчёте.

## Проверки

- Финальная EFI-сборка профиля reason 254 — PASS; EFI 1,577,984 байта, disk image 17,825,792 байта; fingerprint `84325f0316aefc239e2ead4a7d06f063a362bef8bc46441e85a8e469b5f03e1a`; EFI SHA-256 `7de892480ea81754f07cf3b5b30c5267eee60701848e59a28c71ba692d653424`, образ SHA-256 `56cbe1a25c0fce57e6b0d8e0ba49320214c0e467c991c0ff36dd58d296322f9124`.
- QEMU 11.1.0, q35/TCG, 1 CPU, без дисплея: CPL0 `process_create → component_commit → kernel_panic` PASS. UART подтвердил `fault index=11`, тестовую инъекцию и `PANIC: component commit failed`. GUSPAN2: software source, reason `0xFE`, CS `0x8`, CR2 и exception frame нулевые, `VALID002`, stack snapshot 512 байт, CPU остановлен.
- На той же версии исходников аппаратный `#UD` panic — PASS (vector 6, exception source, snapshot 248 байт).
- Обычный CPL3 `user-none` smoke — PASS: два приложения, изоляция, очистка 20 страниц и штатная остановка.
- `tests.kernel.test_panic_dump`: 15/15 PASS; `py_compile` для изменённых Python-модулей — PASS.

## Найденное ограничение проверки worker-профиля

Headless QEMU `workers` завершил гостевой сценарий: 3 компонента созданы/запущены, 75 страниц освобождены, faults=0, `KERNEL: halt`. Кадры `0x110000` и `0x111000` идентифицированы как реестры сетевого runtime и IPv4-интерфейсов; в `tests/kernel/test_boot.py` учёт этих двух штатных живых кадров добавлен. Следующая проверка worker lifecycle всё ещё не принята: host verifier сообщает `charged_pages=24, expected=14`. Его патч для старого однопоточного тарифа требует отдельной проверки; worker acceptance не PASS.

## Границы результата

Финальная пересборка и целевой headless QEMU Stage 794 подтвердили GUSPAN2 reason 254 с fingerprint `84325f0316aefc239e2ead4a7d06f063a362bef8bc46441e85a8e469b5f03e1a`, `VALID002`, CPL0 `CS=0x8`, bounded stack snapshot 512 байт и остановку CPU. Подтверждены также caller reason 255 (Stage 793), один hardware `#UD` и обычный CPL3 smoke по предыдущим проверенным сборкам. Статический поиск в GSL нашёл два прямых `kernel_panic` caller; оба подтверждены отдельными caller-specific QEMU-профилями (reason 254 и 255). FAIL-06 остаётся частичным: открыты остальные обязательные типы исключений, x87/SSE, отказ/повторный вход panic handler, worker lifecycle verifier и общая K8-регрессия.

## Файлы и артефакты

- Изменены на этапе: `src/kernel/core/kernel.gsl`, `tools/host/build_impl.py`, `tests/kernel/test_boot.py`, `docs/roadmap/KERNEL_CHECKLIST.md`, `docs/roadmap/KERNEL_ROADMAP.md`, `CHANGELOG.md`.
- Созданы: `docs/stages/KERNEL_STAGE_794.md`, `docs/reports/control-center/FAIL-06-COMPONENT-COMMIT-PANIC-794.md`.
- Созданные Markdown: `KERNEL_STAGE_794.md` — 38 строк; отчёт Control Center — 11 строк.
- Артефакты reason 254, hardware `#UD`, обычного CPL3 и workers лежат в соответствующих каталогах `build/host/windows-x86_64/debug/qemu-x86_64/`.
- Dev Shell, графический демостенд и экранные кадры не открывались.
