# Этап 610 — FAIL-05: fail-closed проверка checkpoint

**Дата:** 22 ноября 2026 года  
**Карточка Control Center:** `FAIL-05-CHECKPOINT-REJECT-610`  
**Предэтапный Office Git backup:** `df243bb637dd6ff66363c80d3a877713973b1946`  
**Результат:** оба целевых профиля прошли QEMU; FAIL-05 остаётся открытым.

## Реализовано

Добавлен отдельный CPL3-клиент профиля `state-reject`, сохранив существующие `managed_client` и профиль `state-recover`. Формат checkpoint в этой приёмке ограничен тестовой 64-битной записью: версия 1, идентификатор пакета 16, поколение 1, XOR контрольный байт, 32-битное состояние 7001.

После отказа первой генерации службы клиент отправил checkpoint с неверной версией. Служба ответила `IPC_BAD_MESSAGE`, не меняя своё состояние. Отдельный IPC-запрос чтения подтвердил состояние 0 до передачи валидной записи. После этого корректный checkpoint восстановил состояние 7001; новая операция довела его до 7002. Повтор ID операции получил `IPC_DUPLICATE`, число применённых эффектов осталось 1. Старый capability поколения 1 отвергнут; поколение 2 завершилось штатно.

## Проверки

| Проверка | Результат |
|---|---|
| Сборка `--supervisor-case state-reject` | PASS; CPL3 клиент 3688 байт, лимит пакета 4096 байт |
| QEMU acceptance `state-reject` | PASS; malformed checkpoint rejected, state remained 0, valid checkpoint restored, duplicate operation rejected |
| Повтор QEMU `state-recover` | PASS; существующий положительный handoff остался рабочим |
| Очистка обоих профилей | PASS; 40/40 страниц освобождены, 0 живых capability и IPC requests |
| Учет ресурсов и компонентов | PASS обоих QEMU acceptance профилей |

Среда: QEMU 11.1, q35/TCG, UEFI, 128 МиБ, 1 CPU. Хеши образов и отчётов приведены в `TEMP/stage610-fail05-reject/stage610-artifacts.json`.

## Граница результата

Это проверка фиксированного UP/QEMU сценария и синхронного клиента, переживающего отказ службы. XOR обнаруживает только часть случайных ошибок и не является аутентификацией. Клиент и supervisor не переживают собственный отказ, checkpoint не сохраняется на диск или через перезагрузку; общий checkpoint ABI и правила для других классов незавершённых операций не реализованы. Поэтому FAIL-05 отмечен как частично реализованный, не закрыт.

## Изменённые файлы этапа

Строки относительно предэтапного snapshot `df243bb637dd6ff66363c80d3a877713973b1946`:

| Файл | Назначение | Строки +/− |
|---|---|---:|
| `src/services/state_recovery_client.gsl` | Отдельный CPL3 сценарий invalid → query → valid restore → duplicate operation | новый файл, 79 строк |
| `src/services/managed_service.gsl` | Fail-closed checkpoint validation, отказ без записи, query состояния | +13 / −6 |
| `tools/host/app_build.py` | Выбор профиля и отдельного клиента `state-reject` | +3 / −2 |
| `tools/host/supervisor_check.py` | Проверка нового профиля, checkpoint и ресурсов | +16 / −3 |
| `docs/roadmap/KERNEL_CHECKLIST.md` | Обновлённый частичный статус FAIL-05 | +1 / −1 |
| `docs/roadmap/KERNEL_ROADMAP.md` | Актуальный рубеж | +1 / −1 |
| `CHANGELOG.md` | Итог этапа | +4 / −0 |
| `docs/stages/KERNEL_STAGE_610.md` | Отчёт этапа | новый файл, 47 строк |
| `docs/reports/control-center/FAIL-05-CHECKPOINT-REJECT-610.md` | Итог карточки | новый файл, 47 строк |
| `TEMP/stage610-fail05-reject/stage610-artifacts.json` | Хеши исходников, образов и отчётов | новый файл, 150 строк |

Сборки, QEMU логи, снимки и машинные отчёты сохранены в `TEMP/stage610-fail05-reject/`; существующие посторонние изменения проекта не откатывались.
