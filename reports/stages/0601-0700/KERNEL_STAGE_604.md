# Этап 604 — общая UP-регрессия compiler/kernel/integration

**Дата:** 22 ноября 2026 года  
**Карточка:** `SAFE-05-FUZZ-HARNESS-20261121`  
**Предэтапный резерв Office Git:** `3b8d8e0f775b8132bb5cf73609d28388dca702f3`  
**Статус:** host-регрессии пройдены; штатный desktop QEMU gate выявил незавершённую загрузку, SAFE-05 остаётся открыт.

## Результат

- `tests/compiler`: 31/31 PASS.
- `tests/kernel`: 62/62 PASS, включая нативные SAFE-05 fuzz-наборы, IPC, память, устройства, процессы, supervisor, планировщик и очистку.
- `tests/integration`: 21/21 PASS.
- Штатный desktop build: PASS, образ SHA-256 `2a25dc6c1f101f39bc3f53e04ee574d5d225cf76c2e38c6709fd5cc486deab22`.
- QEMU 11.1 / q35 / TCG / UEFI / 128 MiB / 1 CPU, `workers`: PASS; 3 компонента, 72/72 освобождённых страниц, 24 на компонент, faults=0, live resources=0. Образ SHA-256 `9502cddc5926a799b4c78a1037853d196636bb58e28458e778a10a6679ea1688`.

## Обнаруженное ограничение

Штатный desktop QEMU запуск с ASCII-путём доходит до графа загрузки, но не завершает его: `диспетчер_готовности` записывает причину 703. Перед отказом журнал показывает исчерпание лимита страниц: расход 1664 при пределе 1664. Окружение откатывает граф служб. Поэтому этот запуск не засчитан как PASS; требуется локализовать компонент и ресурсный запрос, достигший лимита, и повторить штатную гостевую проверку.

Запуск из каталога с кириллическим именем профиля завершился раньше в QEMU chardev: QEMU не открыл `boot.log`. Повторный запуск в ASCII-каталоге позволил дойти до ОС и выявить реальную причину 703.

## Исправления harness/сборки

- Устранены устаревшие адреса heap и supervisor test buffer.
- Обновлён fixture манифеста: authority bit `32` допустим; запрещённое значение для негативного сценария — `1024`.
- Синхронизированы compiler/kernel fixtures с текущими GSL prelude, UTF-8 и ABI.
- Workspace принимает Unicode build-case без разрешения path traversal; генераторы platform/process assembly пишут UTF-8.

## Артефакты

Логи и сборки: `TEMP/k8-regression-20261122/` (`kernel-stage604-final.log`, `compiler-stage604.log`, `integration-stage604-final.log`, `build-desktop-ascii-stage604.log`, `qemu-workers-stage604.log`, `qemu-desktop-ascii-stage604.log`). Эти локальные временные артефакты не заменяют исходный отчёт и не включаются в Office Git snapshot.

В этом этапе не проверялись SMP, параллельные изменения PTE несколькими CPU или DMA. SAFE-05 и K8 closeout gate остаются открытыми до успешного штатного UP QEMU boot с проверкой всех итоговых ресурсов.
