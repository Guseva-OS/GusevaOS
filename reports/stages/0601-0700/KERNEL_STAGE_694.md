# Этап 694 — OBS-07: исходные строки GSL в аварийном отчёте

**Статус:** source-line инструментирование локально подтверждено; OBS-07 остаётся частичным до гостевой проверки и backtrace.

## Цель

Расширить этап 693: получить точную строку GSL для адреса RIP из `GUSPAN1`, не добавляя отладочную информацию в обычную сборку.

## Реализация

- `gslc.py --debug-info` вставляет `#line` перед GSL-операциями, сохраняя путь исходника и его локальный номер строки после объединения prelude-файлов.
- Сборщик принимает `--kernel-debug-info` только вместе с изолированным `--kernel-panic-test`. Такой профиль компилирует CodeView и создаёт `kernel.pdb`; обычные сборки не получают debug info.
- `build-report.json` фиксирует наличие, размер и SHA-256 PDB.
- `panic_dump.py --image ... --boot-log ...` вычисляет RVA с учётом фактической runtime base и вызывает `llvm-symbolizer` для PE/PDB пары. Адрес вне диапазона образа отвергается.

Для реальной приёмки на тестовом ПК:

```powershell
python tools/host/build.py --kernel-panic-test --kernel-debug-info --out TEMP/stage694-kernel-debug
python tests/kernel/test_boot.py --expect-kernel-panic --build TEMP/stage694-kernel-debug
python tools/host/panic_dump.py TEMP/stage694-kernel-debug/panic-record.bin `
  --map TEMP/stage694-kernel-debug/kernel.map `
  --image TEMP/stage694-kernel-debug/BOOTX64.EFI `
  --symbolizer work/tools/llvm-22.1.8/bin/llvm-symbolizer.exe `
  --boot-log TEMP/stage694-kernel-debug/boot.log
```

## Проверено локально

- `python -m py_compile` для изменённых compiler/build/decoder/test Python-файлов — PASS.
- `python -m unittest discover -s tests/compiler -p test_user_actions.py` — 9 тестов PASS.
- `python -m unittest discover -s tests/kernel -p test_panic_dump.py` — 8 тестов PASS.
- `python tools/host/build.py --kernel-panic-test --kernel-debug-info --out TEMP/stage694-kernel-debug` — `build_status=success`; PDB 2 457 600 байт, SHA-256 `f98a81aba9681a33110c80a209f40d8c037d6c7affccef371725da80d98797da`; EFI SHA-256 `7cbff8d5118d4219bf6ac4f835ae40b7acbf30e54fbaa923ab1b95be1282c11c`.
- Обычная `python tools/host/build.py --out TEMP/stage694-normal-control` — также PASS; `kernel_debug_info=false`, PDB не создавался (`pdb_bytes=0`).
- CLI smoke с синтетической записью и фактическими `kernel.map`, EFI/PDB этой сборки разрешил `gsl_kernel_panic` в `src/kernel/core/kernel.gsl:1015:0`. UART base в smoke был тестовым; реальный panic не запускался.
- `llvm-pdbutil` подтвердил source-line записи и для объединённых русскоязычных GSL-файлов. QEMU/гостевая ОС на компьютере разработки не запускались.

## Ограничения

Декодер теперь может показать точную исходную строку для RIP, если предоставлены EFI/PDB той же сборки и UART base той же загрузки. Он пока не строит backtrace: `GUSPAN1` не сохраняет байты стека, а корректная раскрутка требует безопасного ограниченного чтения kernel stack и проверки unwind metadata. Реальный аварийный dump и совместимость PDB на отдельном тестовом ПК остаются неподтверждёнными.

## Резерв

Предэтапный Office Git snapshot: `d8b8c0ed322771a8ae1542e30ccb52283d1933b8` (`backup/stage-snapshots`).
Результатный snapshot с compiler, debug build и декодером: `5fabaedf34876dd28a1f6e3298e8f98a5dc58561` (`backup/stage-snapshots`).
