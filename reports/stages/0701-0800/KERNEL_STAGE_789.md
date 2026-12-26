# Этап 789 — FAIL-06: гостевая проверка GUSPAN2

**Статус:** целевой аппаратный `#UD`-сценарий прошёл в headless QEMU; FAIL-06 остаётся частичным.

## Резерв

Предэтапный Office Git snapshot: `3ec615000330e428cf8c91972cb31d8c29d9b50e` (`office/backup/stage-snapshots`). Изменения этого этапа выполнялись в канонической папке проекта.

## Что изменено

- Исправлен разбор имён полей UART в `tests/kernel/test_boot.py`: шаблон теперь принимает цифры, поэтому `cr2` сравнивается с записью, а не теряется как отсутствующее поле.
- `kernel_panic` печатает `snapshot_base` и `snapshot_length`, прочитанные из GUSPAN2. QEMU-проверка сверяет их с извлечённой записью.
- Проверка требует точный размер записи, согласованные поля panic, fingerprint сборки, адрес снимка равный сохранённому RSP, длину 1–512, совпадение количества байтов с длиной и отсутствие переполнения адреса.

## Проверки

- Сборка: `python -X utf8 tools/host/build.py --kernel-panic-test --kernel-debug-info --out TEMP/stage789-guspan2-qemu` — PASS.
- Гостевая проверка: `python -X utf8 tests/kernel/test_boot.py --expect-kernel-panic --build TEMP/stage789-guspan2-qemu --timeout 60` — PASS, QEMU 11.1.0, q35/TCG, один CPU, `-display none`.
- QMP извлёк 832 байта. Декодер подтвердил `GUSPAN2`, version 2, `VALID002`, vector 6, error 0, CR2 0. Все сравниваемые поля совпали с UART; source fingerprint совпал с build report.
- `old_rsp = snapshot_base = 0x05a95f08`; `snapshot_length = 248` и в UART, и в записи; извлечено 248 байт, предел формата 512 байт. Код обработчика ограничивает копирование верхней guard-границей выбранного стека.
- Panic CPU остался в halt: QMP status `running`, `HLT=1`.
- `python -X utf8 -m unittest discover -s tests/kernel -p test_panic_dump.py` — 14 тестов PASS; `py_compile tests/kernel/test_boot.py` — PASS.
- EFI SHA-256: `bd328f2cb1e22c9048f6c0fdff6402896dd05815ea4313146c774ec52a4acce3`; образ SHA-256: `a5f78ec2ad6b4376b2231ddcdd578d725a9076f06378788d9016ea154e48cb0c`; source fingerprint: `e6fdb2b25d04b9aba8fa8cf2805cb292bbfff802f46b1e1b8a7fbaa9eddb4b87`.
- Диагностика сохранена в `TEMP/stage789-guspan2-qemu/panic-report.json`; запускался только headless QEMU, GUI и кадры не открывались.

## Границы результата

Подтверждён один контролируемый аппаратный `#UD` в одном CPU QEMU-профиле. Не проверялись остальные исключения, x87/SSE-состояние, программные пути `kernel_panic` без аппаратного кадра, авария самого panic handler, K8-регрессия или физическое оборудование. Поэтому FAIL-06 остаётся частичным.
