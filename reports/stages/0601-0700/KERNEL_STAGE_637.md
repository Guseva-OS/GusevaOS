# Этап 637 — SAFE-08: защита отображений памяти ядра

**Результат: PASS для однопроцессорной границы KERNEL 1.0. SAFE-08 принят в указанном объёме.**

**Предэтапный Office Git backup:** `55d628242a0b2c8a7fc8716795f2ae3ab0469018`.

## Что реализовано

- Проверка дерева страниц ядра теперь отклоняет установленный U/S-бит на каждом присутствующем уровне таблиц. Отчёт отдельно подтверждает отсутствие user-accessible отображений ядра и supervisor-only политику.
- CPL3 read/write-проверки обращаются к адресу `0x1000`, который в госте действительно отображён как supervisor RW/NX. Это отделяет запрет CPL3 по U/S от защиты read-only и NX областей ядра.
- Host-проверка сверяет ожидаемые vector 14 и page-fault error: `5` для чтения и `7` для записи. Оба нарушения изолированы ядром.
- IPC-профили отдельно проверяют отказ для kernel pointer, нулевого адреса и переполняющего диапазона. В каждом профиле два компонента завершились без fault; запросы, полномочия, lease и объектные ссылки очищены.
- Исправлена тестовая конфигурация общего IPC-клиента: адресные профили получили такой же двухстраничный fixture, который клиент использует в проверке 4096-байтового payload. Профили подключены к адаптированной приёмке очистки, а не к устаревшему фиксированному учёту этапа 299.

## Проверки

Unit-проверки `tests.kernel.test_protection` и `tests.kernel.test_process_check`: 5/5 PASS. Тесты мутируют U/S на уровнях PML4, PDPT, PD и PT. `py_compile` изменённых host-файлов и `git diff --check` — PASS.

Пять свежих сборок проверены в QEMU 11.1.0, q35/TCG, UEFI, 128 МиБ, один CPU:

| Профиль | Результат |
|---|---|
| `kernel-read` | PASS: обращение CPL3 на `0x1000` отклонено; vector 14, error 5, отказ локализован. Образ SHA-256 `df96879b185b8ba72eec8603f1fcfdf921bccce51c34024e6b8d2fa1075123a0`. |
| `kernel-write` | PASS: запись CPL3 на `0x1000` отклонена; vector 14, error 7, отказ локализован. Образ SHA-256 `268fd0019fdf1a128e6938afab435e3017c7e136fa1856a918875982261c8eac`. |
| `ipc-kernelptr` | PASS: kernel pointer отклонён до разыменования; 2/2 компонента завершены, 40 страниц возвращено, faults=0, остаточных IPC и полномочий нет. Образ SHA-256 `5893681925a796d9ac3c4887b622196b50a92c65de8ce45717ae2a04d53a495f`. |
| `ipc-null` | PASS: нулевой пользовательский адрес отклонён; 2/2 компонента завершены, 40 страниц возвращено, faults=0. Образ SHA-256 `a2a0c1478a058800fcd71b6d49f487b5673365278f01d6499cc2a2cded62bb32`. |
| `ipc-overflow` | PASS: переполнение диапазона отклонено; 2/2 компонента завершены, 40 страниц возвращено, faults=0. Образ SHA-256 `920dd49fe7cdd05ede0def1993ba082fdc7889fbd7c72a83276743f80e2e1df4`. |

Живые таблицы страниц в QEMU подтвердили `user_accessible_kernel_mappings=false`, `kernel_mappings_supervisor_only=true`, `wx_enforced=true`, CR0.WP и EFER.NXE, 0 writable-executable pages, 28 guard pages для CPL3-проверок, 10 таблиц страниц и отсутствие mapping aliases. Снимок paging также содержит kernel TSS и четыре IST stack tops. В IPC-профилях — 92 guard pages из-за двух CPL3-компонентов; остальные флаги защиты совпадают.

## Границы результата

SAFE-08 принят для UP-контракта KERNEL 1.0. Эти сценарии не подтверждают SMP, полную K8-регрессию или физическое оборудование. В `kernel-read`/`kernel-write` harness отмечает отдельный прежний отказ syscall-проверки legacy demo после целевого page fault; он не маскируется как успешная полная приёмка процесса и не меняет результат адресной SAFE-08-проверки.

## Артефакты

QEMU build/boot/protection reports и журналы находятся в `TEMP/stage637-safe08-kernel-read-final/`, `TEMP/stage637-safe08-kernel-write-final/`, `TEMP/stage637-safe08-ipc-kernelptr-accepted/`, `TEMP/stage637-safe08-ipc-null-final/` и `TEMP/stage637-safe08-ipc-overflow-final/`. Сводный список файлов с размерами и строками: `TEMP/stage637-safe08-evidence/artifact-inventory.md`.
