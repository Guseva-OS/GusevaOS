# Этап1113 — owner binding FS BLK ATA

Статус: код собран, без исполнения и PASS.

1113 — shared-page attach в файловой цепочке FS→BLK→ATA привязан к фактическому отправителю активного IPC. BLK передаёт request_ticket как третий параметр sys78 при входном attach и повторном RW attach перед выдачей READ после I/O. Постоянная ATA-служба передаёт собственный билет запроса BLK; прежний platform_device block route также передаёт ticket. Числа masks, namespace/class/range и физический протокол не менялись. ROOT/FS передают собственные страницы следующему получателю; промежуточный BLK по-прежнему использует отдельную собственную страницу, поэтому owner каждой ступени совпадает с sender, а не с исходным клиентом всей цепочки.

В прежнем FS-маршруте owner binding подключён к семи attach-точкам: буфер READ, дочернее имя, путь, основное имя и повторная stale-проверка, а также существующие обработчики запроса/отказа. Имя/путь запрашивают READ1, выход READ — прежний RW3. В сумме изменено11 attach-точек в четырёх исходниках; нового wire layout или syscall нет. USER/SYSTEM/publisher relay, где owner binding уже был подключён, не ослаблены. Third=0 ядра остаётся прежней совместимостью для других не-IPC потребителей; абсолютная защита всех shared-page API не заявляется.

Исправлены шесть проверок адреса FS после attach: прежнее сравнение с одним IPC_BAD_POINTER пропускало другие отрицательные результаты, включая IPC_DENIED, как будто это адрес. Теперь принимается только адрес в заданном USER VA диапазоне. Такой отказ не должен приводить к разыменованию кода ошибки. Поток именования, object identity, parent generation, linked ticket и алгоритмы дискового ввода-вывода сохранены.

TEMP/safe09-kernel-1113 собран; build_state.validate сверил source fingerprint и образы без исполнения. EFI3026944 Б, SHA-256 e71cb85d12f817cf92930f0564fc060cd08265941fbaf9bb384858685d7adaa0; image SHA-256 c19784e40742fada4cfb33d2ef00fc09337fe79db2ce77a77e04452353a95b2c. GSL/C/Clang и staged diff завершены; статически сверены scope переменных ticket, соответствие owner каждой relay-ступени, mask и проверки USER VA до fetch/copy. QEMU/K8/нативные runtime/физические испытания не запускались. Отказы по подставленному grant и сквозной маршрут текущей сборки ещё не подтверждены исполнением; прежние PASS не переносятся на новый код. SAFE-09/KERNEL1.0 остаются открытыми.

Новых исходников нет. Изменения относительно предыдущего feature-коммита:

```
10	0	CHANGELOG.md
10	0	docs/architecture/FILE_SERVICE_CONTRACT.md
14	6	docs/architecture/safe09-passports/IMPLEMENTATION_MATRIX.md
1	1	src/drivers/platform_device.gsl
1	1	src/drivers/ата_постоянный_маршрут.gsl
2	2	src/services/blk01_служба_блоков.gsl
13	13	src/services/fs01_файловая_служба.gsl
```
