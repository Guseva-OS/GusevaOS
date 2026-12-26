# Этап 902 — FAIL-06: гостевой отказ CPL3 при SIMD-инструкции

**Результат:** PASS для одного UP/QEMU отказного сценария `#NM` в CPL3 и очистки компонента. FAIL-06 остаётся частичным. Код ядра на этом этапе не менялся.

## Основание и резерв

- Предэтапный Office Git snapshot: `7437f018d17e779962c91467013fb5d956f5c57e`.
- Канонический исходный код из `<локальная папка>`.

## Проверка

- Сборка `python tools/host/build.py --user-fault simd --out TEMP/stage902-current-simd-fault`: `build_status=success`.
- `python tests/kernel/test_boot.py --build TEMP/stage902-current-simd-fault --timeout 90`: PASS.
- QEMU 11.1.0, q35/TCG, 128 МиБ, 1 CPU, UEFI; EFI образ SHA-256 `6499e7331dfe2382656e89110fe57cdbe8a72f23d18e20d8548892efd48641f3`.
- SIMD-проба CPL3 завершилась `faulted`, vector 7 (`#NM`), error 0; host report подтвердил один изолированный fault.
- Соседний CPL3-процесс завершился штатно с прогрессом 10 000 000. Возвращено 20 страниц: 10 у отказавшего компонента и 10 у соседа; lifecycle registry: allocated=2, reclaimed=2, occupied=0.
- Сгенерированный `process_stubs.S` устанавливает CR0.TS/MP; SIMD-инструкция в CPL3 вызывает гостевой `#NM`.

## Границы и найденное расхождение

Этап подтверждает запрет SIMD для обычного CPL3-процесса и локализацию его отказа. Он не подтверждает x87 `#MF`, SIMD `#XM` в CPL0, обработку `#NM` в CPL0 или сохранение FP/SSE-регистров при переключении потоков.

Отчёт этапа 087 заявляет изоляцию FP/SSE-контекста через FXSAVE/FXRSTOR. В текущем сгенерированном `thread_stubs.S` этих инструкций нет, а прежний профиль `threads-fp` отсутствует в текущей CLI сборки. Поэтому SCHED-05 повторно открыт до воспроизводимой проверки текущего исходного дерева. Исторический PASS этапа 087 сохранён как исторический результат, не как доказательство текущей реализации.

Полная K8-регрессия относится к этапу 901; на этом этапе она не повторялась. FAIL-06 и SCHED-05 не закрыты.

## Артефакты

- `TEMP/stage902-current-simd-fault/build-report.json`, `boot-report.json`, `process-report.json`, `process_stubs.S`, `boot.log`.
