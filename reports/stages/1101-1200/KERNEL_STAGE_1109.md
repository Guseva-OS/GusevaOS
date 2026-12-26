# Этап1109 — file capability в ancestry IPC

Статус: код собран, без исполнения и PASS.

1109 — успешный sys102 теперь связывает файловый IPC с точным поколением file capability и маской авторизованной операции. Защищённая таблица64x24 Б находится98560..100095 внутри уже выделенного state110592, отдельно от runtime catalog/scratch. Хранятся generation IPC, полный cap и требуемая маска; при release запись очищается, повторное использование request/cap слота не возрождает связь. Один файловый запрос связывается с одним объектным cap; повторная проверка того же cap накапливает права, подмена другим cap отклоняется. Новых syscall, file paths, USER pointers или квот нет.

Общий bounded ancestry checker проверяет текущий запрос и всех предков: полный owner, cap generation/rights, service target, directory parent chain и USER namespace. Поэтому после revoke/parent-close/owner-exit/namespace revoke дальнейший nested dispatch, copy payload и reply не используют прежнюю успешную preflight как бессрочное разрешение. Это закрывает программную щель ожидания BLK READ перед последующей фазой записи: I/O helper сохраняет исходный ticket, и каждая следующая связанная отправка повторно допускается по актуальному праву.

Проверка не освобождает доставленный запрос и сама не прекращает устройство. Уже существующий p_poll отклоняет queued child, а delivered child отмечает cancel-pending; порядок фактического завершения и очистки остаётся прежним. p_reply не публикует нормальный результат при ошибке ancestry. Отмена после принятой записи не считается rollback, последствия уже переданной устройству команды не исчезают. Остальные непроверенные свойства SAFE-09 не объявляются доказанными.

TEMP/safe09-kernel-1109 собран; build_state.validate сверил source fingerprint и образы без исполнения. EFI3016704 Б, SHA-256 ee1856e131ef0b47134fae4c7275cc4e92279647a1b9e2f1b70f2a1dc3826550; image SHA-256 79fd50fc0a210251bc77e3e2ef589e94cd2badcaad3e01a31ceab93462d475f3. GSL/C/Clang, Python AST и staged diff завершены; статически сверены область таблицы, full generation, initialization/release, call graph и сохранение delivered/cancel-pending. QEMU/K8/нативные runtime/физические испытания не запускались. Исполнение текущего общего IPC-кода требует последующей приёмки; SAFE-09/KERNEL1.0 и PASS-статусы не менялись.

Новый src/kernel/core/файловые_операции.gsl: 60 строк. Назначение: generation-bound проверка file operation в IPC ancestry.

Изменения относительно предыдущего feature-коммита:

```
10	0	CHANGELOG.md
10	0	docs/architecture/FILE_SERVICE_CONTRACT.md
15	7	docs/architecture/safe09-passports/IMPLEMENTATION_MATRIX.md
6	2	src/kernel/core/platform_core.gsl
3	0	src/kernel/core/связанные_запросы.gsl
60	0	src/kernel/core/файловые_операции.gsl
1	1	tools/host/build_impl.py
```
