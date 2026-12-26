# Этап 693 — OBS-07: адресное сопоставление аварийного RIP

**Статус:** локальная часть реализована и проверена; OBS-07 остаётся частичным.

## Цель

Сделать декодированный `GUSPAN1` понятнее без запуска гостевой ОС: сопоставить аварийный RIP с ближайшим символом исполняемой секции `kernel.map`, учитывая фактическую базу загрузки UEFI.

## Реализация

- `tools/host/panic_dump.py` принимает вместе `--map` и `--boot-log`.
- База и размер образа читаются из строк UART `MEMORY: image base=` и `MEMORY: image bytes=`.
- Адреса символов из секции `0001` пересчитываются относительно фактической runtime base. Выбирается ближайший предшествующий символ и выводится смещение внутри него.
- RIP вне диапазона загруженного образа, отсутствующая база в карте и отсутствие символов кода приводят к явной ошибке.
- Без дополнительных параметров прежний режим декодирования `GUSPAN1` сохраняется.

Пример для дампа и материалов одной и той же загрузки:

```powershell
python tools/host/panic_dump.py TEMP/stage692-kernel-panic/panic-record.bin `
  --map TEMP/stage692-kernel-panic/kernel.map `
  --boot-log TEMP/stage692-kernel-panic/boot.log
```

## Локальная проверка

- `python -m py_compile tools/host/panic_dump.py tests/kernel/test_panic_dump.py` — PASS.
- `python -m unittest discover -s tests/kernel -p test_panic_dump.py` — 6 тестов PASS.
- Покрыты релокация адреса, ближайший предшествующий символ `.text`, игнорирование data symbols, RIP вне образа и отсутствие данных о runtime image в UART.
- `python tools/host/build.py --out TEMP/stage693-symbolization` — EFI-сборка PASS; `build_status=success`, EFI 1 978 368 байт, SHA-256 `5cf14f55ef62dc71ae242eeed24fb1912397ce1c13b273addbee74106bd50436`.
- CLI smoke с синтетической записью и реальным `kernel.map` этой сборки — PASS, результат `efi_entry + 0x1`. Это проверка host-декодера, не гостевой panic.
- QEMU и гостевая ОС на компьютере разработки не запускались.

## Ограничения

Результат — ближайший символ линковщика, а не точная строка файла или номер строки. Сборка пока не предоставляет line-level debug info, а `GUSPAN1` не содержит байтов стека. Полный stack unwind и точную привязку аварии к исходникам нельзя считать выполненными. После получения panic dump на тестовом ПК необходимо проверить символизацию на адресах фактической сборки.

## Резерв

Предэтапный Office Git snapshot: `9e8bbae97865e6a0f81128b3ec2ee866db996e0f` (`backup/stage-snapshots`).
Результатный snapshot с исходниками этапа: `d162aae666875a4827601b094281eb387e39ff61` (`backup/stage-snapshots`).
