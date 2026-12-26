# Этап 621 — FAIL-05: общий GSL-контракт scalar checkpoint v1

**Дата:** 23 ноября 2026 года  
**Карточка Control Center:** `FAIL-05-SHARED-CHECKPOINT-ABI-621`  
**Предэтапный Office Git backup:** `0a9a6ed7bdc7605ba85aafe04e8f9b190cb03769` (`office/backup/stage-snapshots`)  
**Результат:** PASS в четырёх адресных UP/QEMU-профилях для текущего scalar checkpoint envelope.

## Изменение

Общий формат v1 вынесен в CPL3/GSL-действия: упаковка записи выполняется клиентом, а версия, package ID, generation и контрольная сумма проверяются службой. Модули упаковки и проверки разделены, чтобы тестовые приложения не включали неиспользуемый код и укладывались в действующий лимит 4096 байт для legacy process creation.

Запись содержит 8-битные поля версии, package ID, generation и XOR checksum, а также 32-битное целочисленное значение. Ядро получает обычную непрозрачную IPC-нагрузку; проверка и интерпретация остаются в CPL3. XOR checksum обнаруживает некоторые случайные повреждения, но не обеспечивает аутентичность и не является криптографической защитой.

## Приёмка

| Профиль | Результат |
|---|---|
| `state-recover` | PASS: клиент упаковал значение 7001; служба восстановила его, применила операцию до 7002; повтор IPC ID отклонён как `IPC_DUPLICATE` |
| `state-reject` | PASS: три некорректные записи отвергнуты до восстановления; затем валидное восстановление и защита от повторной операции прошли |
| `state-owner-fault` | PASS: fault клиента изолирован; новая генерация не приняла его volatile checkpoint |
| `state-supervisor-fault` | PASS: fault тестового CPL3-супервизора после завершённого восстановления изолирован |

Во всех четырёх профилях QEMU acceptance завершилась `PASS`; после завершения каждого профиля освобождены 40/40 частных страниц, живые capability, IPC requests и ожидающие процессы — 0. Артефакты сохранены в `TEMP/stage621-state-{recover,reject,owner-fault,supervisor-fault}/`. Основной профиль: QEMU 11.1.0, q35/TCG, UEFI, 128 МиБ, 1 vCPU; `KERNEL: halt`. Образ `state-recover` SHA-256: `496a8d1fb5e89d5b9a322d9506c1792648c94250f2938d5b97110fa362b00069`; EFI SHA-256: `d5af8305f3d261a6770290cc540442699a119ab9e7aec6706d81dea1f6216063`.

## Созданные и изменённые файлы

| Файл | Строк | Назначение |
|---|---:|---|
| `src/services/контракт_снимка_упаковка.gsl` | 24 | CPL3/GSL-упаковщик scalar записи v1 |
| `src/services/контракт_снимка_проверка.gsl` | 27 | Проверка записи и чтение payload на стороне службы |
| `src/services/managed_client.gsl` | 87 | Создаёт checkpoint общим упаковщиком в режиме восстановления |
| `src/services/managed_service.gsl` | 71 | Проверяет checkpoint общим CPL3/GSL-проверяющим модулем |
| `tools/host/app_build.py` | 181 | Подключает нужную часть контракта к соответствующим test fixtures |
| `docs/roadmap/KERNEL_CHECKLIST.md` | 889 | Записывает результат 621, оставляя FAIL-05 открытым |
| `docs/roadmap/KERNEL_ROADMAP.md` | 1 | Обновляет актуальную границу FAIL-05 |
| `CHANGELOG.md` | 4007 | Добавляет запись этапа |
| `work/control-center/FAIL05-SHARED-CHECKPOINT-ABI-621-task.json` | 12 | Статус и доказательства карточки Control Center |
| `work/control-center/offline-data.js` | 1 | Перегенерированные автономные данные CRM |
| `work/control-center/offline-state.js` | 1 | Перегенерированное состояние CRM |
| `docs/stages/KERNEL_STAGE_621.md` | 45 | Отчёт этапа |
| `docs/reports/control-center/FAIL-05-SHARED-CHECKPOINT-ABI-621.md` | 10 | Краткий отчёт карточки Control Center |

## Граница результата

Этап стандартизует только scalar envelope v1 для текущего тестового сценария. Он не определяет сериализацию произвольного состояния, долговременное хранение, аутентичность снимка, правила повторного выполнения классов операций или отказ production supervisor посреди handoff. FAIL-05 остаётся открытым. Проверены UP/QEMU-профили; SMP, общая K8-регрессия и soak-test этим этапом не проверялись. Ядро, syscall ABI и политика полномочий не изменялись.
