# Этап 790 — FAIL-06: отдельная диагностика программной паники

**Статус:** программный вызов проверен в headless QEMU и больше не изображается как аппаратный GUSPAN2; сам бинарный GUSPAN2 для программного пути пока не формируется. FAIL-06 остаётся частичным.

## Резерв

Предэтапный Office Git snapshot: `d9fe01b3d7fdf63db7066cfc3a3e52bc262c4b40` (`office/backup/stage-snapshots`). Изменения сделаны в канонической папке проекта.

## Что изменено

- `kernel_panic` теперь различает вызов с адресом аппаратной записи и программный вызов с нулевым адресом. В программной ветви он не читает память по адресу 0 и не объявляет несуществующую запись GUSPAN2; UART сообщает `PANIC-SOFTWARE` и код причины.
- Добавлен отдельный тестовый build mode `--kernel-panic-software-test`. Он вызывает GSL `kernel_panic` напрямую после настройки IDT, не создавая аппаратный exception frame.
- `test_boot.py --expect-kernel-software-panic` проверяет маркер программной причины, отсутствие ложной метки `PANIC-DUMP`/`EXCEPTION`, и состояние CPU `HLT=1`.
- Для совместимости обычный `--kernel-panic-test` сохранил прежний `boot_mode=kernel-panic-test`.

## Проверки

- Software panic: `python -X utf8 tools/host/build.py --kernel-panic-software-test --out TEMP/stage790-software-panic` — PASS.
- Headless QEMU: `python -X utf8 tests/kernel/test_boot.py --expect-kernel-software-panic --build TEMP/stage790-software-panic --timeout 60` — PASS, QEMU 11.1.0, q35/TCG, один CPU. UART сообщил `PANIC-SOFTWARE: reason=254`; CPU остановлен.
- Аппаратная регрессия: отдельная panic/debug сборка `--kernel-panic-test --kernel-debug-info` и `test_boot.py --expect-kernel-panic` — PASS. GUSPAN2 по-прежнему извлечён через QMP: 832 байта, fingerprint и поля сверены, снимок 248 байт, `HLT=1`.
- Декодер: 14 unit tests PASS; `py_compile` для host-сборщика, QEMU-теста и exception codegen — PASS.
- Software EFI SHA-256 `2ca35e85f811b32fd4e7cbc5d493dda0b0ed43c30413c254842867e9d492e675`, образ SHA-256 `76174a656210b026a3f198675f8d9becc716808fbd23cd50073de9a6aecc0523`.
- Exception EFI SHA-256 `c0a2f51eff5eaff35fbc7682befc739dafc3f14e084644e72b6b1c33905ef5d5`, образ SHA-256 `c6e1a98c74802f15676eac675cb0c82fae01f50293acb82373c89b6bc40fb906`.
- Source fingerprint обоих профилей `6b5a0942127dcdaecc021ca45cbca7e73058a5ee1b8baa2e67e512728a55c5d4`.
- Протоколы: `TEMP/stage790-software-panic/panic-software-report.json` и `TEMP/stage790-exception-panic/panic-report.json`. QEMU запускался только с `-display none`; экраны и кадры не просматривались.

## Граница

Этот этап подтверждает безопасную диагностику программного вызова и отсутствие чтения по нулевому адресу. Он **не** создаёт бинарную запись GUSPAN2 для программной паники. Для этого нужен kernel-owned адрес записи и определённая семантика полей без аппаратного кадра; пока не принято решение о формате и атомарном commit-маркере. Не проверялись программное восстановление регистров, x87/SSE, авария самого обработчика и общая K8-регрессия. Следующий шаг FAIL-06 — спроектировать и проверить явный программный GUSPAN2 без подделки CPU-контекста.
