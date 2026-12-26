# Этап1118 — независимый USER controller общего backend

Статус: код собран, без исполнения и PASS.

1118 — написан отдельный CPL3 USER controller поверх уже работающих BLK/ATA. Новый startup4 [GSHARE01, source namespace, capacity, root ID] включает общий режим; прежний startup для выделенной цепочки сохранён. Источник разрешается sys108 из kernel registry, не из клиентского payload: берутся полные ID BLK/ATA и stable device key. capacity задаёт доверенный root; этот конструктор не выполняет IDENTIFY, реальные BLK/ATA независимо проверяют фактическую ёмкость.

USER method1 с прежними GUSERCTL/GUSERCTW принимает config64 [FS catalog index, FS binding, device key, first LBA, end LBA, 0,0,0] и полный client ID в value. Проверяются размер/нулевые резервы, предел LBA28, диапазон, ключ, READ/RW. Через существующие sys63/110 запускается только доверенная USER FS, через sys107 создаётся её собственный USER namespace с kernel-проверкой участников и неперекрытия. Затем создаются SEND, выполняется bootstrap FS с capacity/namespace; method5 возвращает принадлежащий клиенту SEND и namespace. Никаких новых портов ATA и повторной настройки общего BLK нет.

STOP, отказ создания и restart очищают namespace и собственную USER FS, пропуская заимствованные BLK/ATA. Явный method6 повторно использует тот же источник и MOUNT/recovery, без форматирования. Недействительный source namespace запрещает пересоздание; новый backend generation автоматически не подставляется. Потеря управляющего ACK обрабатывается прежним cleanup. Это не обещание независимости от отказа master controller: он по-прежнему управляет общими BLK/ATA, и их остановка инвалидирует зависимые USER namespaces.

TEMP/safe09-kernel-1118 собран; build_state.validate подтвердил source fingerprint. EFI3035136 Б, SHA-256 7b5cb867b7f349339ebb2f5134ab7561a8cb4656dad6f6a0489d3026ded0e2c7; image SHA-256 e8be0cbadfdf69c900f284c22076e56e1c79d91fae41bf7402ada117d58673d7. Статически сверены root/full-ID gates, границы config/descriptor/scratch, borrowed teardown и сохранение прежнего режима. Первая компиляция обнаружила несбалансированный select в новой проверке; выражение разбито на последовательные проверки, повторная сборка завершена. Испытания QEMU/K8/нативные runtime/физические не запускались. Совместное исполнение нескольких FS и recovery текущего кода не подтверждены. Boot policy/default storage не менялись; автоматического provisioning нет. SAFE-09/KERNEL1.0 и PASS-статусы не менялись.

Создан src/services/общий_пользовательский_маршрут.gsl — 64 строки: гостевой конструктор USER FS над заимствованными BLK/ATA и выбор режима контроллера.

Изменения относительно предыдущего feature-коммита (отчёты добавлены отдельно):

```
10	0	CHANGELOG.md
16	8	docs/architecture/safe09-passports/IMPLEMENTATION_MATRIX.md
7	2	src/services/диспетчер_системного_хранилища.gsl
64	0	src/services/общий_пользовательский_маршрут.gsl
1	0	tools/host/app_build.py
```
