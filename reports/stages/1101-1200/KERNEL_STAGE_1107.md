# Этап1107 — загрузочный маршрут доверенных пакетов

Статус: код собран, без исполнения и PASS.

1107 — гостевой readiness supervisor теперь вызывает доверенный CPL3 loader после успешного MOUNT SYSTEM. Из защищённого RX-кода boot policy читаются ожидаемое canonical имя, store index, authority, start, binding/alias и до4 аргументов. Loader сравнивает имя проверенного signed manifest с этим ожидаемым именем до публикации; замена записи хранилища другим подписанным именем не наследует заданные права. После sys113 supervisor использует обычный sys63 и связывает lifecycle потомка syscall110. Успех sys63 означает создание компонента, а не READY/здоровье приложения.

Installer authority16384 выдан только защищённой boot-записи readiness supervisor (275→16659). Загружаемые пакеты по-прежнему не могут получить installer bit через runtime descriptor. Пустая политика ключей закрывает допуск; существующая JSON-политика не изменена, список load по умолчанию пуст. Хранилище остаётся выключенным. Непустой load при disabled storage возвращает отказ, не включает I/O автоматически. Таблица конфигурации2720..2943 отделена от transport/scratch/heap metadata и политики3072.

Опциональный load в прежней политике version1 — список до128 записей с точными полями name/store_index/authority/start/binding/alias/arguments. Имя и индекс уникальны; маска0..16383; start — bool; запуски требуют уникальных binding1..64999, alias1..2^32-1 и до4u64 аргументов. При start=false binding/alias равны0 и arguments пуст. Порядок задаётся политикой: зависимости должны быть опубликованы раньше; отсутствующая зависимость отклоняет текущий шаг. Python выполняет только проверку формы и упаковку RX-слов; весь доверенный допуск и запуск выполняет гостевой GSL.

Шаги самостоятельны, вся последовательность не объявляется атомарной. При ошибке текущего шага supervisor сохраняет pending ID/каталожную запись/поколение, останавливает созданного потомка и отзывает текущую публикацию. Удержанные session/grant/map/heap/SEND и pending stop/revoke повторно очищаются в idle; ссылки не отбрасываются при ошибке. Ранее успешно созданные приложения этой последовательности не объявляются откатанными. Владелец root SEND закрывает его после окончания экспорта; загрузчик не закрывает заимствованный канал между пакетами.

Сборка TEMP/safe09-kernel-1107 завершена; build_state.validate сверил source fingerprint и образы без исполнения. EFI3014656 Б, SHA-256 aefcd31a08a25c0be2987ec92a579c46b5ec84862a46684a7f2bbd374de9f276; image SHA-256 236076d5b2680a776a9fc299cdcdb123647d1502d6ada37a88e3e0f0afdd9422. GSL/C/Clang, Python AST и staged diff завершены; статически сверены offsets, bounds, имя/права, sys63 args/lifecycle, retained cleanup и неизменный disabled default. QEMU/K8/нативные runtime/физические испытания не запускались. Boot route написан, но запуск загруженного пакета/ошибки/READY ещё не подтверждены. SAFE-09/KERNEL1.0 и приёмочные статусы остаются открыты.

Новый src/services/запуск_доверенных_пакетов.gsl: 88 строк. Назначение: реальный гостевой boot route и повторная cleanup.

Изменения относительно предыдущего feature-коммита:

```
12	0	CHANGELOG.md
12	0	docs/architecture/FILE_SERVICE_CONTRACT.md
17	7	docs/architecture/safe09-passports/IMPLEMENTATION_MATRIX.md
1	1	src/kernel/core/platform_acceptance.gsl
8	2	src/services/диспетчер_готовности.gsl
7	1	src/services/загрузчик_доверенного_пакета.gsl
88	0	src/services/запуск_доверенных_пакетов.gsl
1	0	tools/host/app_build.py
47	1	tools/host/package_boot_policy.py
```
