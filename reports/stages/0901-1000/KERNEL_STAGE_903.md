# Этап 903 — SCHED-05: повторная приёмка текущего FP/SSE-контекста

**Результат: PASS в ограниченной границе CPL3, один CPU, QEMU.** Воспроизведён профиль `threads-fp` на текущем исходном дереве; main и child поток одного компонента сохранили независимые x87/SSE состояния через реальные переключения планировщика.

## Основание и резерв

- Предэтапный Office Git snapshot: `0a2879ca9b23a9d5269b63d1f74672505f346139`.
- Канонический исходный код: `<локальная папка>`.

## Изменения и проверка

- Восстановлен воспроизводимый `threads-fp` профиль: platform runtime запускает именно worker-пакет с CPL3-пробой, а не пакет тестового устройства.
- Сборка `TEMP/stage903-sched05-fp-probe-r28`: `build_status=success`, `platform_case=threads-fp`.
- `python tests/kernel/test_boot.py --build TEMP/stage903-sched05-fp-probe-r28 --timeout 90`: `result=PASS`.
- QEMU 11.1.0, q35/TCG, 128 МиБ, один CPU, стандартный UEFI; EFI SHA-256 `e68d019800dfc183223ba3b8c9cc20581f4217e380776007a54126ebe6eef1f8`; образ SHA-256 `b3baae5e5506131e9d7ef9ca2885c27dee06a1411dd9f5df261b2bcabb35f82b`.
- Гостевой acceptance: `fp_sse_context_isolation=PASS`; main XMM0=`0x13572468`, child XMM0=`0x24681357`; main x87=`1.0`, child x87=`0.0`; main завершился кодом `905`.
- Scheduler зарегистрировал 17 переключений. Компонент `65537`, прогресс `5`, faults `0`; возвращено 14 страниц; остаточные capabilities, IPC requests, device leases и object references — `0`.

## Вывод и границы

SCHED-05 повторно подтверждён для проверенного пути FXSAVE64/FXRSTOR64 и двух CPL3-потоков одного компонента на UP/QEMU. Это не проверка AVX/XSAVE, SMP, более двух потоков, физического оборудования, x87-арифметики или всех значений MXCSR. Этап 902 остаётся отдельной проверкой CPL3 SIMD denial; этот этап не закрывает FAIL-06 и не заменяет общую K8-регрессию.

## Артефакты

- `TEMP/stage903-sched05-fp-probe-r28/build-report.json`
- `TEMP/stage903-sched05-fp-probe-r28/platform-report.json`
- `TEMP/stage903-sched05-fp-probe-r28/boot-report.json`
- `TEMP/stage903-sched05-fp-probe-r28/boot.log`
- `tests/kernel/fixtures/threads_fp_current.S`

## Файлы этапа

| Файл | Изменение | Строки |
|---|---|---:|
| `tests/kernel/fixtures/threads_fp_current.S` | Создана гостевая main/child FP-проба | 158 |
| `tools/host/build_impl.py` | Исправлен выбор worker mode для `threads-fp` | +12 / −5 относительно pre-stage snapshot |
| `docs/stages/KERNEL_STAGE_903.md` | Отчёт этапа, включая эту таблицу | 41 |
| `docs/reports/control-center/SCHED-05-FP-SSE-903.md` | Отчёт Control Center | 22 |
| `docs/roadmap/KERNEL_CHECKLIST.md` | Этап 903 и результат SCHED-05 | +2 / −1 |
| `docs/roadmap/KERNEL_ROADMAP.md` | Актуальная точка проекта | +1 |
| `CHANGELOG.md` | Запись результата | +6 |
