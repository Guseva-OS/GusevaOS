# Этап 696 — OBS-07: host-разбор цепочки RBP

**Статус:** debug-профиль и host-инструмент собраны; синтетическая цепочка разрешена через PDB. Гостевой backtrace не проверен, OBS-07 остаётся частичным.

## Цель

Использовать снимок `GUSPAN2` для ограниченной диагностики цепочки вызовов на host, не включать отладочные frame pointers в обычный образ.

## Изменения

- Для `--kernel-panic-test --kernel-debug-info` GSL-компилятор добавляет CodeView, `-fno-omit-frame-pointer` и `-mno-omit-leaf-frame-pointer`.
- Обычная сборка не включает эти флаги. `build-report.json` содержит `kernel_frame_pointers`.
- `panic_dump.py --frame-pointer-unwind` читает пару `previous RBP / return address` только внутри сохранённого фрагмента `GUSPAN2`; декодер требует совпадения начала снимка с сохранённым RSP, проверяет выравнивание, восходящий порядок и лимит глубины 64.
- Каждая найденная return address может быть сопоставлена с ближайшим символом map и строкой GSL через CodeView/PDB. Результат помечается `heuristic-frame-pointer-chain`.
- Декодер явно сообщает, почему цепочка остановлена. Отсутствие или обрезание снимка не вызывает чтения за его границей.

## Проверки на компьютере разработки

- `python -m py_compile` изменённых compiler/build/decoder/test файлов — PASS.
- `python -m unittest discover -s tests/kernel -p test_panic_dump.py` — 14 PASS.
- `python -m unittest discover -s tests/compiler -p test_user_actions.py` — 9 PASS.
- Debug-профиль `python tools/host/build.py --kernel-panic-test --kernel-debug-info --out TEMP/stage696-kernel-debug` — PASS; `kernel_frame_pointers=true`; PDB 2 457 600 байт.
- Debug EFI SHA-256: `3ec3cea241256a29911df62828670e686272eedd73a1f11ee9365c927c167662`; PDB SHA-256: `e4c2500a512d8894eebcc611ad45ba48939302962b007adb72468268ea0eb710`.
- Обычная `python tools/host/build.py --out TEMP/stage696-normal-control` — PASS; `kernel_frame_pointers=false`, PDB отсутствует; EFI SHA-256 `837cefb8a670513eaf5546b387977da94b44a5b59e9faa90675aed28b6099642`.
- CLI smoke на вручную созданной синтетической записи GUSPAN2 прочитал две искусственные рамки и разрешил обе в `gsl_kernel_panic`. Это проверяет host-алгоритм, не гостевой снимок.
- QEMU и тестовый ПК не запускались.

## Границы результата

RBP-chain — эвристика: она предполагает обычную x86-64 frame-pointer convention и может остановиться при tail calls, повреждении, отсутствии текущего кадра в 512-байтовом фрагменте либо при необычном пути исключения. Тестовый debug build не доказывает, что реальная авария сохранит такой кадр. Не закрыты guest panic extraction, надёжность unwind, x87/SSE, software-panic пути и общий критерий OBS-07.

## Резерв

Предэтапный Office Git snapshot: `47ae0a8af4a1dcb3d76791773f83cbad7110c541` (`backup/stage-snapshots`).
