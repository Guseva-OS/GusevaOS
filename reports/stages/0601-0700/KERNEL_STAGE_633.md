# Этап 633 — FAIL-05: отказ владельца после отправки restore-запроса

**Дата:** 23 ноября 2026 года  
**Карточка Control Center:** `FAIL-05-HANDOFF-633`  
**Предэтапный Office Git backup:** `f8528a0254de7af4e6dde4489a48f44e608ce420` (`backup/stage-snapshots`)  
**Результат:** PASS для адресного сценария UP/QEMU; FAIL-05 остаётся частично реализованным.

## Что проверено

В CPL3 fixture клиент сначала отправляет три некорректных checkpoint (версия/идентификатор/контрольная сумма) и проверяет отказ до изменения состояния. Затем он передаёт валидный checkpoint `package=16, generation=1, payload=7001` новой генерации службы. После отправки restore-запроса клиент уступает планировщику, служба принимает запись и формирует ответ; до чтения ответа клиент намеренно получает CPL3 page fault. Служба фиксирует состояние `7001`, последний запрос `8`, число выполненных побочных операций остаётся `0`. То есть результат восстановления на стороне службы установлен, а клиент, потерявший подтверждение, не выполняет автоматический повтор.

Supervisor остаётся работоспособным, забирает событие штатного выхода службы и завершает работу. Старый handle прежней генерации отвергнут. В конце QEMU-среза освобождены все 40/40 частных страниц; live capabilities, IPC requests, threads и waiters равны нулю. Ошибки клиента изолированы.

Профиль тестовый: изменены GSL fixture-клиенты/служба/supervisor и host-приёмщик. Ядро и syscall ABI не менялись. Это не подтверждает сохранение произвольного состояния, durable journal, production retry policy или обмен соседнего приложения после отказа. Поэтому пункт FAIL-05 не закрыт.

## Приёмка

| Проверка | Результат |
|---|---|
| Python syntax для `app_build.py` и `supervisor_check.py` | PASS |
| Свежая сборка `python tools/host/build.py --out TEMP/stage633-restore-request-fault --supervisor-case state-restore-request-fault` | PASS |
| QEMU `python tools/host/qemu_acceptance.py --build TEMP/stage633-restore-request-fault --timeout 45` | PASS |
| Повторный сценарий `state-reject` | PASS |
| Повторный сценарий `state-recover` | PASS |
| Повреждённые метаданные | 3 отказа до валидного восстановления; счётчик отказов = 3 |
| Неопределённое подтверждение | служба сохранила 7001; applied operations = 0; автоматического повтора нет |
| События жизненного цикла | fault поколения 1; штатный выход поколения 2; supervisor получил событие |
| Очистка | 40/40 страниц; capabilities/requests/threads/waiters = 0 |

QEMU 11.1.0, q35/TCG, UEFI, 128 МиБ, 1 vCPU; загрузка завершилась `KERNEL: halt`. Образ SHA-256: `e364663b3a6e858a25bb192f4d2f52ac8403106960a87f6992203588ff526c5f`; EFI SHA-256: `b3d249feade22160ad32a54bd1c1556c766eff010209760bd9c99bbfdb2cc517`. Артефакты находятся в `TEMP/stage633-restore-request-fault/`.

## Ограничения и оставшаяся работа

- Не проверен IPC-обмен отдельного соседнего CPL3-приложения после отказа и восстановления.
- Не реализован durable checkpoint/journal: файловая система и пакетное хранилище для этого ещё отсутствуют.
- Универсальная сериализация произвольного состояния и применение политики повторов в production-клиентах остаются открытыми.
- Это UP/QEMU проверка, не K8-регрессия, SMP или физическая приёмка.

## Файлы этапа

| Файл | Строк | Назначение |
|---|---:|---|
| `src/services/state_recovery_client.gsl` | 97 | Fault после отправки restore-запроса, до чтения ответа |
| `src/services/managed_service.gsl` | 77 | Обработка checkpoint и штатное завершение после потери владельца |
| `src/services/supervisor.gsl` | 56 | Ограниченный опрос lifecycle event после отказа |
| `tools/host/app_build.py` | 164 | Сборка нового отказного профиля |
| `tools/host/supervisor_check.py` | 240 | Проверка состояния, fault, события и cleanup |
| `docs/roadmap/KERNEL_CHECKLIST.md` | 835 | Актуальное состояние FAIL-05 и история этапа |
| `docs/roadmap/KERNEL_ROADMAP.md` | 4 | Текущая граница реализации и ограничения |
| `CHANGELOG.md` | 2805 | Запись этапа |
| `docs/stages/KERNEL_STAGE_633.md` | 40 | Полный отчёт этапа |
| `docs/reports/control-center/FAIL-05-RESTORE-REQUEST-FAULT-633.md` | 19 | Карточка отчёта Control Center |
