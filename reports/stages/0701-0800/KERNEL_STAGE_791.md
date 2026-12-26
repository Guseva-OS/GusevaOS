# Этап 791 — FAIL-06: бинарный GUSPAN2 для программной паники

**Статус:** адресный программный и аппаратный panic-сценарии прошли headless QEMU; FAIL-06 остаётся частичным.

## Резерв

Предэтапный Office Git snapshot: `cfe7f28c0d26942370290e6bbdac6d147aabdb7a` (`office/backup/stage-snapshots`). Работа выполнена в канонической папке проекта.

## Что изменено

- Для программного `kernel_panic` добавлен машинный GSL-effect `panic_software_record(reason)` и assembly-маршрут формирования записи; версия bootstrap-компилятора поднята до GSL 0.0.16.
- Программная запись сохраняет версию/размер GUSPAN2, GPR snapshot на ABI-границе panic helper, fingerprint исходников, причину в `error`, отдельный невозможный для x86 vector sentinel `0xffffffffffffffff`, нулевые `CR2` и `entry_frame`, а также снимок известного стека до 512 байт. `RIP` указывает на адрес возврата вызывающего кода, `old_rsp` — на стек сразу после адреса возврата; `RFLAGS` фиксируется до отключения прерываний.
- `VALID002` публикуется последней записью. Повторный вход в panic-маршрут приводит к halt без повторной записи.
- UART явно различает `source=software`; диагностическая причина и адрес/границы снимка извлекаются host-тестом. Декодер отмечает `source_kind` и выводит программную причину.
- Software test проверяет GUSPAN2 через QMP `pmemsave`, fingerprint, sentinel, reason, нулевые поля аппаратного кадра, диапазоны стека и остановку CPU. Hardware `#UD` повторно проверен на регрессию.

## Проверки

- `py_compile` для GSL-компилятора, exception codegen, декодера и QEMU-теста — PASS.
- `python -m unittest tests.kernel.test_panic_dump -v` — 15 тестов PASS, включая новый тест software sentinel.
- Software build: `python tools/host/build.py --out TEMP/stage791-software-panic --kernel-panic-software-test` — PASS. Headless QEMU `python tests/kernel/test_boot.py --build TEMP/stage791-software-panic --expect-kernel-software-panic --timeout 25` — PASS; GUSPAN2 832 байта, reason 254, stack snapshot 416 байт, `HLT=1`.
- Hardware build: `python tools/host/build.py --out TEMP/stage791-hardware-panic --kernel-panic-test` — PASS. Headless QEMU `python tests/kernel/test_boot.py --build TEMP/stage791-hardware-panic --expect-kernel-panic --timeout 25` — PASS; аппаратный vector 6, stack snapshot 248 байт, `HLT=1`.
- Оба дампа совпали с build fingerprint `bc97f1c67462d1770e46b0005c19140f580de4e0af846b70fa9556036fe751ef`; build report указывает GSL 0.0.16.
- EFI SHA-256: software `1b19d10654b8d9f9258a106bb76465413d4261ffcd31e10e947c3f2531ce5c11`; hardware `905cb64848158ef86fce05ec82827f6e59154b0567939162e60cc0ef05989045`.
- Образы SHA-256: software `d93ee77fc4bb0d436b1a9e06359bd5810b6ac1ed22c15bad49508389eeec432b`; hardware `a6d563bec05b1a0b87b290d31835946e3b9524467b04a02cf332d4fa8a2aa061`.
- Артефакты и записи QEMU: `TEMP/stage791-software-panic` (материал в рабочем архиве) и `TEMP/stage791-hardware-panic` (материал в рабочем архиве). Запускался только QEMU с отключённым дисплеем; графическую среду не открывали.

## Границы результата

Проверены один программный panic с причиной 254 и один аппаратный `#UD` на q35/TCG, один CPU. Не проверены прочие аппаратные исключения, все места программного вызова, x87/SSE-состояние, отказ/повторный вход самого panic handler и полная K8-регрессия. FAIL-06 не принят.
