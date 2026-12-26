# Этап 1100 — постоянный USER WRITE/COMMIT

Статус: код собран, без исполнения и PASS.

1100 — в постоянной USER-службе написаны WRITE/COMMIT по действующему односекторному FSW1/redo контракту. WRITE читает owner-issued READ grant, проверяет версию/поколение/границы/checksum/padding, отсоединяет mapping и повторно разрешает kernel WRITE authority до создания приватной транзакции. Transaction ID связывает namespace UID и монотонный счётчик, а запись — полного owner, file capability, object generation, диапазон и защищённый home LBA. COMMIT повторяет проверку по своему активному ticket и использует linked I/O. Потеря ACK WRITE удаляет заготовку; закрытие/отзыв связанного права сбрасывает её. Ошибка/unknown COMMIT закрывает том до recovery и не объявляется откатом.

READ-only конфигурация GUSERCTL сохранена. Отдельная явная команда доверенного контроллера GUSERCTW назначает USER READ|WRITE; от файлового клиента класс/маска не принимаются. OPEN_CHILD принимает прежние 16 байт имени (READ) или 24 байта имя/rights(1 либо 3); WRITE-право не выдаётся каталогу и DOS read-only файлу. Extra OPEN содержит размер в младших 32 битах и object generation в старших. Первая запись меняет только диапазон внутри первого сектора существующего файла без изменения длины.

Redo перенесён с абсолютных LBA11/12/13 на volume base+11/12/13 для USER, с проверкой reserved sectors/BPB/FSInfo/backup и диапазона home. Нулевая база сохраняет старый SYSTEM/FS маршрут. До открытия RW-тома читается COMMIT; корректный подтверждённый redo повторяется и очищается по прежнему протоколу. Повреждение/неизвестный результат не открывает том. Добавлена проверка нулевых хвостов commit/descriptor. Диагностический checkpoint перенесён с 3496 в 1976: прежде он изменял данные внутри вторичного секторного scratch после READ.

Перед RW-mount написан полный DFS поддерживаемого дерева без рекурсии: валидные 8.3 имена, глубина/цепочки, отдельная quota-bound bitmap всех достигнутых кластеров. Повторный кластер между файлами/каталогами запрещает RW, чтобы WRITE файла не менял чужой файл или directory sector. Bitmap выделяется из кучи службы, освобождается после обхода; при отказе освобождения адрес сохраняется для повторной очистки. Внутренний allocator возвращает 1 при освобождении — это явно учтено.

Syscall78 получил необязательный third=активный IPC ticket: ядро сравнивает owner grant с фактическим sender. USER READ/WRITE используют этот путь для защиты от подстановки токена другого владельца, адресованного той же службе. Third=0 сохраняет старый attach ABI; статический поиск не обнаружил прежних вызовов с ненулевым third. Это проверка конкретной привязки, не полная защита SMP/всех прежних grant consumers.

Образ TEMP/safe09-kernel-1100 собран, build_state.validate сверил source fingerprint и образы без исполнения. EFI 2930688 Б, SHA-256 b0966366c0c045213d90fbbde0aa25de12ecc11e7337f8aa6d27643f8f3c4afb; image SHA-256 7f33fad29cf28b4493947e37a76a5a0ad53c8378da1740df34e0c540d1954dfe. Встроенный USER GUP 49424 Б (код45264, entry38596), SHA-256 20a5dc37b32e2e7c6e4d193c8a242c4b6a2f8ae10adb1bfc2b1d04230e0d9c67. Standalone USER GUP45328 Б, SHA-256 ff70aa365b2e27ae626abc15b8eb0adf0a093b0c182e36bda3b5e6491b9476d2. Статически сверены source diff, адреса staging/redo/allocator, owner/ticket/capability привязки, bitmap/DFS и Python AST. QEMU/K8/нативные runtime/физические испытания не запускались.

Ограничения: CREATE/REPLACE/TRUNCATE/RENAME, выделение/рост файлов, многосекторные изменения, автоматический выбор USER volume/client и runtime-активация доверенных пакетов остаются незавершёнными. Quota bitmap может отказать большому RW-томy; успешная сборка не подтверждает производительность или фактический I/O. Общий helper/recovery и syscall78 требуют будущей согласованной приёмки. Новых обязательных критериев не добавлено; SAFE-09/KERNEL 1.0 и исторические PASS не изменялись.

Новый исходник src/services/пользовательская_запись.gsl — 188 строк: staging/commit/recovery и глобальная проверка кластерных ссылок перед RW mount. Существующий USER том — 247 строк, frontend — 224 строки.

Добавлено/удалено относительно предыдущего feature-коммита:

```
16	0	CHANGELOG.md
16	0	docs/architecture/FILE_SERVICE_CONTRACT.md
19	5	docs/architecture/safe09-passports/IMPLEMENTATION_MATRIX.md
18	1	src/kernel/core/platform_runtime.gsl
1	1	src/services/fs01_файловая_служба.gsl
51	25	src/services/блоки_и_журнал.gsl
7	5	src/services/диспетчер_системного_хранилища.gsl
188	0	src/services/пользовательская_запись.gsl
22	4	src/services/пользовательский_том.gsl
1	2	src/services/системный_каталог.gsl
36	14	src/services/служба_пользовательских_файлов.gsl
1	1	tools/host/app_build.py
```
