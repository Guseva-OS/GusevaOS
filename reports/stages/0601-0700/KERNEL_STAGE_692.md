# Этап 692 — FAIL-06: версионированный аварийный дамп ядра

**Статус:** реализация и сборка PASS; гостевая проверка ожидает отдельный тестовый компьютер. FAIL-06 не принят.

## Цель

Сохранить диагностический контекст фатального исключения CPL0 в фиксированную запись до смены стека и передачи управления GSL panic handler. Не менять изоляцию исключений CPL3 и не запускать гостевую ОС на машине разработки.

## Формат `GUSPAN1`

Запись занимает 320 байт. Все числа — little-endian. Поле завершения записывается только после остальных данных.

| Смещение | Размер | Поле |
| ---: | ---: | --- |
| 0 | 8 | Сигнатура ASCII `GUSPAN1\0` |
| 8 | 4 | Версия формата: 1 |
| 12 | 4 | Размер записи: 320 |
| 16 | 8 | Маркер завершения ASCII `VALID001` |
| 24–88 | 9 × 8 | Вектор, код ошибки, RIP, CS, RFLAGS, прежние RSP/SS, CR2, адрес кадра исключения |
| 96–112 | 3 × 8 | CR0, CR3, CR4 |
| 120–232 | 15 × 8 | RAX, RBX, RCX, RDX, RSI, RDI, RBP, R8–R15 |
| 240–271 | 32 | SHA-256 входов сборки и манифеста (`source fingerprint`) |
| 272–319 | 48 | Зарезервировано, нули из BSS |

Fingerprint относится к входам сборки, не к итоговому PE-файлу. SHA-256 EFI остаётся в `build-report.json`. Адрес записи публикуется в UART как `EXCEPTION: dump_address=`. Host-декодер `tools/host/panic_dump.py` проверяет размер, сигнатуру, версию и commit-маркер.

## Изменения

- Обработчик CPL0 исключения записывает GPR до использования рабочих регистров, сохраняет нормализованный аппаратный кадр и CR0/CR2/CR3/CR4, копирует fingerprint и последним публикует `VALID001`.
- GSL выводит версию формата, адрес записи и базовые поля исключения, затем останавливает CPU.
- `--kernel-panic-test` создаёт отдельный образ с намеренным `#UD` сразу после установки IDT. Это не меняет обычный профиль.
- `tests/kernel/test_boot.py --expect-kernel-panic` на тестовом ПК ожидает `#UD`, извлекает запись через QMP `pmemsave`, декодирует её и сверяет поля с UART и fingerprint из build report.

## Проверено на машине разработки

- `python -m py_compile` для изменённых Python-файлов — PASS.
- `python -m unittest discover -s tests/compiler -p test_user_actions.py` — 7 PASS.
- `python -m unittest discover -s tests/kernel -p test_panic_dump.py` — 3 PASS.
- `python tools/host/build.py --kernel-panic-test --out TEMP/stage692-kernel-panic` — `build_status=success`; компилятор и линкер создали EFI.
- В `kernel.map` присутствуют `kernel_build_id` и `panic_record`; включённый fingerprint совпадает с хешем `source_sha256` в build report.
- EFI: 1 385 472 байта, SHA-256 `1ae37a3b74c7a1db1fccf87e9fad6f741a87d9a5c2192573c935683831804b08`. Образ диска: SHA-256 `6bad2b3bf5f81ee20db9c0bb6ea2939b38dd0943b56ff7485604560b9f70fb08`.
- QEMU/гостевой код здесь не запускался.

## Проверка на отдельном тестовом ПК

Получить этот этап из Office Git snapshot, который будет записан в карточке Control Center, затем в корне проекта выполнить:

```powershell
python tools/host/build.py --kernel-panic-test --out TEMP/stage692-kernel-panic
python tests/kernel/test_boot.py --expect-kernel-panic --build TEMP/stage692-kernel-panic
python tools/host/panic_dump.py TEMP/stage692-kernel-panic/panic-record.bin
```

Приёмка требует `panic-report.json` с `result=PASS`, совпадающие UART/record поля, marker `VALID001`, совпадение fingerprint с `build-report.json` и CPU в состоянии HLT. Сохранить сам `panic-record.bin`, `panic-report.json`, `boot.log` и `qemu.stderr.log` для разбора.

## Границы

Версия 1 не сохраняет x87/SSE, стековые байты и расширенное состояние CPU. GSL вызовы `kernel_panic` вне общего аппаратного обработчика передают нулевой адрес и не имеют полного машинного кадра; эти пути остаются открытыми. Один успешный `#UD` не закрывает все причины kernel panic и не заменяет K8-регрессию. До тестового ПК гостевая приёмка и полезность дампа не подтверждены.
