# Этап1114 — постоянный USER OPEN(path)

Статус: код собран, без исполнения и PASS.

1114 — постоянная USER-служба получила единый OPEN(path) поверх своего реального mount/lookup/chain/BLK пути, без fixture signatures. Новый совместимый вариант method1/value=kernel namespace несёт inline payload48: rights/u64, length/u64, path[32]. Путь1..25 Б с нулевым padding снимается syscall55 до I/O в приватный work57344..61439, затем разбирается тем же canonical ASCII8.3 parser, до2 каталогов/3 сегментов. Абсолютный путь, dot/traversal, colon, пустой сегмент, неверное имя и padding отвергаются до обхода. Прежний OPEN с payload0/rights8 открывает корень без изменения формата.

Обход использует пользовательский_дочерний_открыть и реальные private directory/FAT snapshots; весь I/O связан с исходным ticket. Только конечный объект получает cap: sys101 для файла, sys104 для каталога, с прежней проверкой USER namespace/полного владельца/маски. Файлы принимают1/2/3 с запретом WRITE read-only файла; каталоги32/96 (прежнее1 преобразуется в32). Это начальный OPEN от namespace, не производная операция от чужого parent cap; OPEN_CHILD по-прежнему сохраняет kernel parent chain.

До2 промежуточных каталогов остаются приватно удержанными в полях конечного объекта144/152/160, вне public handles. Снятие последней local ledger ссылки освобождает и эти slots; отказ обхода/выдачи cap также убирает созданные временные объекты. Полный owner/namespace cleanup и escrow недоставленного ответа используют прежний reaper. Повторно использованный slot получает новое object generation. Промежуточные каталоги не становятся пользовательскими полномочиями или новыми глобальными путями.

TEMP/safe09-kernel-1114 собран; build_state.validate сверил source fingerprint и образы без исполнения. EFI3028992 Б, SHA-256 99ade6a0dcff4d781d70d161f32ae1b6e6d1edcfe09429c796db055b3dfcd1df; image SHA-256 fe78cc680b2e1ce4416d3ed493ef9b8d5e516598439f9a0632f5349aa37e420c. GSL/C/Clang и staged diff завершены; статически сверены snapshot до ожиданий, parser bounds, private work/transaction offsets, masks/namespace issuance, отказ без partial handle и освобождение приватных предков. QEMU/K8/нативные runtime/физические испытания не запускались. Исполнение текущего OPEN(path) и возврат object slots ещё не подтверждены; исторический fixture PASS не считается его приёмкой. SAFE-09/KERNEL1.0 и PASS-статусы не менялись.

Новых исходников нет. Изменения относительно предыдущего feature-коммита:

```
10	0	CHANGELOG.md
10	0	docs/architecture/FILE_SERVICE_CONTRACT.md
15	7	docs/architecture/safe09-passports/IMPLEMENTATION_MATRIX.md
22	1	src/services/пользовательский_том.gsl
77	8	src/services/служба_пользовательских_файлов.gsl
```
