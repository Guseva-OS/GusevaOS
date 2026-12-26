# Этап 834 — восстановление нативной линковки platform-тестов

**Результат:** общий linker helper добавляет заглушку `gsl_rt_panic_software_record` для no-entry DLL. Полная адресная группа platform-тестов прошла 10/10. Карточка DEV-04 остаётся в работе; этап не закрывает DMA-подсистему.

## Причина

`rust-lld` отклонял DLL для `test_ipc_cancel_request`: сгенерированный объект ядра ссылается на `gsl_rt_panic_software_record` из `gsl_process_create`, `gsl_kernel_panic` и `gsl_process_dispatch`. Harness создаёт DLL без точки входа и не выполняет panic path, но линкеру всё равно нужен символ. Два старых теста обходили это локальными заглушками, остальные восемь — нет.

## Изменение и проверка

- В `tests/kernel/test_platform.py` введён единый `link_platform_test_dll`: он компилирует no-op bridge для Windows ABI и линкует его с тестовым объектом.
- Все десять platform DLL harness используют общую функцию; ядро, ABI и production linker не менялись.
- `python -m py_compile tests/kernel/test_platform.py` — PASS.
- `PlatformTests.test_ipc_cancel_request` — PASS: cancellation, повтор, уведомление `IPC_CANCELLED`, stale ticket и очистка ресурсов.
- `PlatformTests.test_ipc_reply_wrong_owner` — PASS: посторонний владелец получает `IPC_STALE`, корректный владелец проходит проверку.
- `PlatformTests.test_dma_domain_lifecycle` — PASS: 14 preflight отказов, жизненный цикл QI и изоляция двух requester.

## Ограничения

Полный `python tests/kernel/test_platform.py` — PASS: 10/10 тестов за 187.533 секунды. Изменений GSL/codegen/образа не было, поэтому сборка и QEMU в этапе 834 не требовались; headless-QEMU результат остаётся отдельным доказательством этапа 833. Полная K8-регрессия и физическая DMA не заявляются. Dev Shell и графический демостенд не запускались.

## Резерв

Предэтапный Office Git snapshot: `afc0c586ecd1b1ba4b581189ce30e747ecda2647`; отправка в `office/backup/stage-snapshots` подтверждена.

Подробный список файлов и изменений — в отчёте Control Center (материал в рабочем архиве).
