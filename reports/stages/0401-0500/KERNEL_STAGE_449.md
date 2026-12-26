# Этап 449 — SAFE-04: повторное создание CPL3-потока syscall 73

**Решение Codex: принять адресную CPL3/QEMU-проверку; SAFE-04 остаётся открытым.** Предэтапный Office Git snapshot: `ac53a8edb7f95c7ad3e6358b198ffbf1a76b33a2`. ABI не расширялся; отдельный HUP-пункт не создавался — работа относится к согласованному SAFE-04.

## Что обнаружено и исправлено

Проверка повторного использования слота после syscall 74 прошла, но первая QEMU-приёмка отклонила очистку компонента: у двух worker-компонентов в resource ledger оставалась квота потоков. Причина — `p_reap` вызывал `p_uncharge(...,4)`, который списывает только одну единицу, хотя расход считал главный и дополнительный поток.

`p_reap` теперь одним проверяемым списанием освобождает полный фактический расход квоты потоков через `p_charge(state,id,4,threads,true)`. Если списание не удаётся, очистка аварийно останавливается с диагностикой вместо оставления скрытой утечки. Запись потока дополнительно обнуляется. Host-приёмка проверяет нулевую thread quota во всех 32 resource slots и выводит массив значений в `platform-report.json`.

## Результат

Два CPL3 worker-компонента повторно создали дочерний поток после его штатного self-end через syscall 74; занятый слот снова возвращал `IPC_LIMIT`. Повторное создание завершилось результатом `1`, конечная проверка активного слота — `IPC_LIMIT`. Потоки продолжили scheduler-soak: 16/16 IPC-ответов, по 6000 PIT-тиков на поток. После завершения компонентов проверяющая сторона подтвердила три очищенных компонента, 50 возвращённых страниц `[14,18,18]`, `faults=0`, нулевые registry references, device leases и thread quotas.

Свежая сборка и QEMU 11.1.0 / q35 / TCG / 128 МиБ / 1 CPU — **PASS**. Образ SHA-256: `d562bea1bab4764d7c1bc8afc6ccf84763a7f00b9e21f5007b159b71de389c2a`; EFI SHA-256: `f6ede1820de56dbef9a58327fe39b3fab8f7ed6a021eff09dcc55d6df67159d3`.

## Проверка

```powershell
python -X utf8 tools/host/build.py --out TEMP/stage449-syscall73-thread-reuse --platform-case scheduler-latency
python -X utf8 tools/host/qemu_acceptance.py --build TEMP/stage449-syscall73-thread-reuse --timeout 240
```

Машинные свидетельства — `platform-report.json`, `boot-report.json`, `build-report.json` и `boot.log` в каталоге этапа. В `platform-report.json` все 32 записи `remaining_thread_quotas` равны нулю. Полный перечень, размеры, SHA-256 и число строк текстовых файлов сборки — `artifact-index.json`.

## Изменённые исходники

| Файл | Изменение от предэтапного snapshot | Строк в файле |
|---|---:|---:|
| `src/kernel/core/platform_runtime.gsl` | +10 / −9 | 3212 |
| `tools/host/platform_check.py` | +18 / −8 | 2037 |

## Записи проекта

| Файл | Назначение | Строк |
|---|---|---:|
| `CHANGELOG.md` | Журнал этапов | 2895 |
| `docs/roadmap/KERNEL_CHECKLIST.md` | Текущая точка и SAFE-04 | 712 |
| `docs/roadmap/KERNEL_ROADMAP.md` | Текущая точка дорожной карты | 324 |
| `docs/stages/KERNEL_STAGE_449.md` | Этот отчёт | 50 |
| `docs/reports/control-center/SAFE-04-SYSCALL73-THREAD-REUSE-449.md` | История результата карточки Центра | 33 |
| `TEMP/stage449-syscall73-thread-reuse/artifact-index.json` | Опись 102 артефактов сборки | 618 |
| `TEMP/stage449-syscall73-thread-reuse/platform-report.json` | Машинная host-приёмка | 169 |
| `TEMP/stage449-syscall73-thread-reuse/boot-report.json` | Итог QEMU-приёмки | 699 |
| `TEMP/stage449-syscall73-thread-reuse/boot.log` | Гостевой журнал | 262 |
| `TEMP/stage449-syscall73-thread-reuse/build-report.json` | Сборка и SHA-256 | 197 |

**Границы:** это адресная однопроцессорная проверка. Она не закрывает SAFE-04 целиком, SMP или полную K8-регрессию. Сериализация конкурирующих захватов одного thread slot на SMP не проверялась.

Итоговый объём этого файла: 50 строк.
