# Этап 636 — SAFE-07: отдельное полномочие для диагностических трасс

**Результат: PASS; SAFE-07 принят в проверенной UP/QEMU-границе.**

## Что изменено

Добавлено полномочие `debug_diagnostics` (бит 1024), отдельно от `read_system_stats` (бит 128). Маски полномочий компонентов теперь допускают это значение. Маркерные UART-трассы в диспетчере syscall, которые CPL3 мог включить значениями в собственной памяти, выполняются только при наличии `debug_diagnostics`. Закрыты трассы этапов 375, 394–397, 413, 438, 453–467 и 475, включая вызовы syscall 2, 48, 50, 73, 75 и 77.

Syscall 75 оставлен обычным интерфейсом получения индекса текущего потока: он требуется многопоточному коду и сам по себе не является отладочным syscall. Syscall 50 остаётся незарезервированным и не получает новой функциональности. Ограничено именно раскрытие внутренних трасс через UART. Снимок системной статистики syscall 47 по-прежнему требует отдельный `read_system_stats`.

## Проверки

Предэтапный Office Git backup: `d32af41ac7c6140929a1d9de563c67a0cb86a12a`.

Проверки исходников:

- `python -X utf8 -m py_compile tools/host/build_impl.py tools/host/platform_check.py` — PASS.
- `python -X utf8 -m unittest tests.kernel.test_components.PolicyTests -v` — 6/6 PASS.
- `git diff --check` по изменённым исходникам — PASS.

Два свежих образа проверены в QEMU 11.1.0, q35/TCG, UEFI, 128 МиБ, один CPU:

| Профиль | Результат |
|---|---|
| `surface-no-stats` | PASS: без `debug_diagnostics` CPL3-маркеры не создают UART-трассы syscall 75/50; syscall 47 без `read_system_stats` возвращает `IPC_DENIED`, все 16 контрольных слов остаются неизменными. Освобождены 10 страниц, faults=0, остаточных component resources=0. Образ SHA-256: `627770220dbd566b8e9ca4618dce646f63239dc2fedd27163eeb4a33ce8e24d8`. |
| `safe07-debug-authorized` | PASS: выдано `debug_diagnostics` вместе с `display_output`; разрешённые трассы видны, syscall 47 по-прежнему возвращает `IPC_DENIED`, 16 контрольных слов неизменны. Освобождено 10 страниц, faults=0, остаточных полномочий/запросов/device leases/object references нет. Образ SHA-256: `f3158a390b93bbaa4a3c5d116392d2d2c1c8751801c5db943738b7e62b81ccad`. |

Размер каждого образа `guseva-p0.img` — 17 825 792 байта; `BOOTX64.EFI` — 1 299 968 байт.

## Границы результата

Это проверка двух целевых UP/QEMU-профилей и указанного набора диагностических маркеров. Она не подтверждает полную SAFE-04/K8-регрессию, SMP, физическое оборудование или политику выдачи полномочий производственным службам. Нет новых syscall и изменений ABI. Syscall 75 не запрещён диагностическим правом, поскольку является используемым API идентификации текущего потока.

## Изменённые исходники

| Файл | Строк в итоговом файле | Назначение |
|---|---:|---|
| `src/kernel/core/components.gsl` | 95 | Допуск бита 1024 в manifest и проверке полномочий |
| `src/kernel/core/lifecycle.gsl` | 147 | Допуск отдельного права при выделении компонента |
| `src/kernel/core/platform_acceptance.gsl` | 1824 | Целевой CPL3-профиль с диагностическим полномочием |
| `src/kernel/core/platform_runtime.gsl` | 4416 | Проверка права вокруг маркерных UART-трасс в диспетчере syscall |
| `src/drivers/platform_safe07_diagnostics.gsl` | 50 | CPL3-клиент для негативной и положительной проверки прав |
| `tools/host/build_impl.py` | 621 | Профиль сборки SAFE-07 |
| `tools/host/component_policy.py` | 39 | Имя права и битовая маска |
| `tools/host/platform_check.py` | 4702 | Приёмка обоих профилей и проверка журналов/очистки |
| `tests/kernel/test_components.py` | 145 | Тест раздельности `debug_diagnostics` и `read_system_stats` |

Подробная опись двух каталогов сборки и результатов QEMU: `TEMP/stage636-safe07-evidence/artifact-inventory.md`.
