# Этап 551 — SAFE-05: syscall 54, список wait-any через границу PTE

**Статус:** целевой Windows native профиль PASS; SAFE-05 остаётся открытым.

## Зачем это нужно

Syscall 54 принимает набор IPC-, timer- и IRQ-источников из памяти CPL3. Список может начинаться у конца страницы. Ядро должно скопировать весь список целиком до разбора и регистрации; недоступная вторая PTE не должна оставлять частный снимок или внутреннее ожидание.

## Выбранный механизм и связи

Профиль строит две принадлежащие компоненту страницы с корректными forward/reverse mappings и вызывает настоящий GSL `p_syscall(54)`. Адрес 32-байтового набора расположен так, что первые 16 байт находятся в конце первой страницы, а вторые 16 — в начале следующей. Это проверяет совместную работу syscall с PTE-aware copy-in, проверкой владельца кадра, wait-any записью, IRQ leases и планировщиком.

Если не проверять полный диапазон до копирования, дырка второй PTE может оставить частичный kernel scratch; если разрешать регистрацию до разбора всего набора, компонент может получить неполное ожидание.

## Результат

- При удалённой второй PTE syscall вернул `IPC_BAD_POINTER`; 32-байтовый kernel scratch, wait-any record и waiter record не изменились.
- После восстановления PTE обе страницы были помечены `User/RO/NX`. Полный список двух живых IRQ leases был принят; вызов вернул `IPC_EMPTY`, поскольку события не были готовы, а внутреннее ожидание осталось очищенным.
- Проверка выполнялась после детерминированного fuzz этапа 550 и перед продолжением штатного IRQ/timer сценария.

## Проверка и границы

- `python -X utf8 -m py_compile tests/kernel/test_platform.py` — PASS.
- `$env:GUSEVA_PLATFORM_WAIT_ANY_ONLY='1'; $env:GUSEVA_PLATFORM_TEST_COUNTS='2'; python -X utf8 -m unittest tests.kernel.test_platform.PlatformTests.test_common_objects_and_devices -v` — PASS, 1 unittest, Windows native, Clang/rust-lld, 14.454 с.
- Изменён только native harness. QEMU и загрузочный образ не запускались; SMP, конкурентное изменение PTE и полная K8-регрессия не проверялись. Этап не закрывает SAFE-05.

Предэтапный Office Git backup: `08d68dea894ed8d71cb14c15b7e6f0225e43cf7c` (`551 — SAFE-05 syscall 54 cross-PTE copy-in`).

## Изменённые файлы

| Файл | Строки относительно backup | Назначение |
|---|---:|---|
| `tests/kernel/test_platform.py` | +28 / −3 | Cross-PTE input и атомарный отказ syscall 54. |
| `docs/architecture/РЕЕСТР_АРХИТЕКТУРНЫХ_РЕШЕНИЙ.md` | +1 / −1 | Ссылка на новое cross-PTE доказательство wait-any. |
| `docs/roadmap/KERNEL_ROADMAP.md` | +1 / −1 | Актуальная точка SAFE-05. |
| `docs/roadmap/KERNEL_CHECKLIST.md` | +2 / −2 | Текущий этап и границы проверки. |
| `CHANGELOG.md` | +6 / −0 | История внедрения и проверки. |
| `docs/stages/KERNEL_STAGE_551.md` | 39 строк | Полный отчёт этапа. |
| `docs/reports/control-center/SAFE-05-SYSCALL54-CROSS-PTE-551.md` | 9 строк | Запись результата в историю Control Center. |
