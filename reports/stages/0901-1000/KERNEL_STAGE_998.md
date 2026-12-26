# Этап 998 — аудит возможности supervisor recovery для FS-01

**Статус: BLOCKED BY ARCHITECTURE, реализация recovery не выполнена; SAFE-09 остаётся в работе.**

## Результат аудита

Следующий критерий SAFE-09 — восстановление FS-01 под супервизором при сохранении живого независимого CPL3-соседа. Перед интеграцией проверена совместимость текущих путей запуска.

- `service_start` в `src/kernel/core/supervisor.gsl` сейчас допускает только `package_id == 2` и создаёт замену через `process_create(state, 1, ...)`: цель фиксирована на компонентном слоте 1.
- Supervisor acceptance пакует три программы фиксированно в порядке client / managed service / supervisor (`tools/host/app_build.py`). Его проверки восстановления используют именно этот тестовый service.
- FS-01 runtime-профиль `blk-route` требует четыре роли: file client, BLK service, FS-01 service и ATA driver. В существующей раскладке слот 1 занят BLK service, а FS-01 располагается отдельно; слепой вызов `service_start` заменил бы не FS-01, а BLK service.
- В текущем FS-01 QEMU profile запуск файловой службы происходит напрямую, без supervisor bundle. Поэтому существующий supervisor PASS не является доказательством FS-01 recovery.

## Решение

Не объединять эти профили искусственно и не объявлять recovery пройденным. Чтобы выполнить критерий, нужен системный service bundle/registry с явным идентификатором целевого сервиса и зависимостями FS-01 → BLK → ATA, либо отдельный согласованный managed-service topology. Затем один QEMU сценарий должен перезапустить именно FS-01 и доказать revalidation нового поколения handles, отсутствие частичного состояния и сохранение IPC у живого соседа.

## Проверки и артефакты

- Код и runtime профили прочитаны: `src/kernel/core/supervisor.gsl`, `tools/host/app_build.py`, `tools/host/build_impl.py`, `src/services/fs01_файловая_служба.gsl`.
- Исходники на этапе 998 не менялись; гостевой supervisor recovery не запускался и не заявляется как PASS.
- Предэтапный Office Git snapshot: `55c7ccb7a42009abd44bf65dee1e1472ecd6950d`.

## Следующая работа

Спроектировать и реализовать минимальный выбор цели службы по проверяемому manifest ID с сохранением авторизации/поколений и безопасного порядка остановки зависимостей. После этого собрать интегрированный bundle: FS-01 + BLK/ATA dependencies + supervisor + живой CPL3-сосед и проверить recovery одним гостевым сценарием. До этой проверки пункт остаётся открытым.
