# Этап1117 — namespace BLK по sender IPC

Статус: код собран, без исполнения и PASS.

1117 — sys108 поддерживает дополнительный безопасный вариант выбора namespace по живому IPC ticket backend. Старый namespace handle по-прежнему возвращает80 Б. Билет имеет другой low-tag257..320; kernel проверяет, что caller является текущим получателем активного запроса, получает полный sender и ищет единственный active namespace с owner=sender/backend=caller. Нет совпадения — отказ; несколько совпадений — IPC_DUPLICATE. Буфер не задаёт owner/class/rights. После прежней полной проверки RW диапазона80 Б возвращается тот же descriptor, а результат ticket-варианта — точный namespace handle. Обычный вариант handle/return80 сохранён.

Постоянный BLK применяет этот вариант перед разбором data request. Full owner/backend/device и stable device key сверяются с защищённой конфигурацией конкретного ATA endpoint; first/end/mask берутся из kernel descriptor и проверяются против фактической ёмкости. Так один настроенный backend может принимать запросы зарегистрированных независимых FS owners на том же устройстве, сохраняя различие USER/SYSTEM и запрет выхода за assigned range. namespace дальше передаётся прежнему ATA validator; grant owner binding и linked ancestry остаются включёнными.

Выбранные client/namespace/range/mask локальны одной операции и восстанавливаются после её ответа/cleanup, поэтому очередной клиент не наследует её scope, а idempotent bootstrap не меняется последним запросом. Новых компонентов, потоков, физических устройств, глобальных путей и автоматического provisioning не добавлено; предел namespaces32 и компонентов32 сохранён. Каждый FS owner должен иметь один однозначный namespace на данном backend; неоднозначность не разрешается выбором первого. Дополнительные тома по-прежнему регистрирует доверенный root/controller, обычный клиент этого права не получает.

TEMP/safe09-kernel-1117 собран; build_state.validate сверил source fingerprint и образы без исполнения. EFI3032576 Б, SHA-256 9d19271c792a7724d010caff679a375ef14af2ff470abf34785f74d9ea579083; image SHA-256 9d959b6bdf1c93c81855dc62a6fe7e6549279a7cde385519415de48133f37192. GSL/C/Clang и staged diff завершены; статически сверены ticket format/liveness/receiver, full-ID lookup, duplicate refusal, output preflight, descriptor offsets, per-request restoration и повторная ATA/namespace проверка. QEMU/K8/нативные runtime/физические испытания не запускались. Работа нескольких FS owners и изоляция томов текущей сборки ещё не подтверждены. SAFE-09/KERNEL1.0 и PASS-статусы не менялись.

Новых исходников нет. Изменения относительно предыдущего feature-коммита:

```
10	0	CHANGELOG.md
10	0	docs/architecture/FILE_SERVICE_CONTRACT.md
13	5	docs/architecture/safe09-passports/IMPLEMENTATION_MATRIX.md
23	2	src/kernel/core/пространства_хранения.gsl
21	0	src/services/blk01_служба_блоков.gsl
```
