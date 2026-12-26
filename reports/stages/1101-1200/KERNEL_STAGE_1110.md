# Этап1110 — owner-bound SYSTEM upload

Статус: код собран, без исполнения и PASS.

1110 — SYSTEM upload получил owner-bound транспорт через CPL3 storage controller. Для CHUNK6 исходный READ grant адресуется диспетчеру; sys78 с текущим root IPC ticket проверяет его владельца. Полная4096-байтная страница снимается в отдельную controller-owned страницу, исходный mapping отсоединяется до пересылки. После повторной проверки живого ticket создаётся READ-only grant, адресованный только SYSTEM-службе. Связанный RPC сохраняет ancestry исходного запроса. SYSTEM CHUNK теперь использует sys78(...,READ1,свой ticket), проверяя owner=фактический controller, а не произвольный чужой token.

Relay удерживает reserve1096/page1104/grant1112/input mapping1120; при ошибке detach/revoke/unmap/release ссылка не стирается. Cleanup выполняется после запроса и включён в существующий STOP/teardown; его отказ прекращает рабочую фазу маршрута. Резервируется отдельная страница, не соседние данные контроллера. Входные размеры/offset/version/session по-прежнему проверяет SYSTEM parser, подпись и hash проверяются по приватному собранному snapshot. Коды SERVICE_* явно исключены из успешного результата подготовки grant.

В SYSTEM upload mapping записывается в уже существующее retained поле1920 до чтения; при ошибке отсоединения поле остаётся для повторной очистки в основном цикле. Экспорт использует прежний тот же retained механизм. Чужой grant и отменённый запрос не обходят owner gate. Прямой caller→SYSTEM CHUNK сохраняет прежний формат, но теперь тоже требует owner-issued READ grant; через controller root передаёт grant на controller, а controller выдаёт свой grant SYSTEM. Формат stream/session не менялся.

TEMP/safe09-kernel-1110 собран; build_state.validate сверил source fingerprint и образы без исполнения. EFI3018240 Б, SHA-256 9c88e90c0256cac39cd124eca6430016f3a0127b6a69fd385bb6e6d9c553370f; image SHA-256 97fcec097652296f60796d2c642805ae5dbed06c4289fc50d8f55ea5f82fc494. GSL/C/Clang, Python AST и staged diff завершены; статически сверены holder/receiver, диапазоны VA/данных, linked ticket, snapshot до пересылки и retained cleanup. QEMU/K8/нативные runtime/физические испытания не запускались. Исполнение нового маршрута ещё не подтверждено; SAFE-09/KERNEL1.0 и PASS-статусы не менялись.

Новый src/services/прокси_системного_пакета.gsl: 77 строк. Назначение: гостевой owner-bound snapshot relay и retained cleanup.

Изменения относительно предыдущего feature-коммита:

```
10	0	CHANGELOG.md
10	0	docs/architecture/FILE_SERVICE_CONTRACT.md
15	7	docs/architecture/safe09-passports/IMPLEMENTATION_MATRIX.md
3	2	src/services/диспетчер_системного_хранилища.gsl
77	0	src/services/прокси_системного_пакета.gsl
5	4	src/services/служба_системных_пакетов.gsl
2	0	tools/host/app_build.py
```
