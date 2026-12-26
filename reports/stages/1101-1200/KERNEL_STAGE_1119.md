# Этап1119 — допуск непосредственно при PIO-команде

Статус: код собран, без исполнения и PASS.

1119 — написан связанный kernel-допуск одной портовой команды в постоянном ATA-маршруте. Ранее sys106/namespace проверялись до IDENTIFY; между этой проверкой и READ/WRITE драйвер выполнял длительный PIO-обмен и мог уступать CPU. Новый sys116 копирует приватный descriptor72 целиком, проверяет версию, value8, права1/2, непустой диапазон без переполнения, живой билет с ancestry и поколением, действующий namespace, backend=sender, device=caller, диапазон и mask. Kernel-связь исходного запроса отдельно должна подтверждать FS owner→BLK→device: поколение child, service и живой parent ticket с sender=namespace owner. Знания namespace или SEND недостаточно. Затем проверяется прежний caller-owned port lease и разрешённый интервал, и только после всех проверок выполняется один OUT8. Ожиданий и выделения heap в этом механизме нет.

Descriptor72: [version1, lease, port, value8, ticket, namespace, first unit, unit count, required rights]. Второй и третий syscall arguments обязаны быть0. Это связанный допуск существующего портового вывода, не ATA-протокол в kernel: opcode, соответствие required rights операции и дальнейшая обработка устройства остаются ответственностью доверенного CPL3-драйвера. Прежний raw port ABI сохранён и не объявляется недоступным для привилегированного драйвера. Область реализации — существующий UP-контракт; SMP этим изменением не реализуется.

Постоянные READ и WRITE используют sys116 непосредственно для выдачи data-команды после IDENTIFY/подготовки регистров. WRITE больше не выдаёт команду после отказа подготовки одного из регистров. Для старого прямого WRITE сохранена оболочка с прежней сигнатурой. После успешного OUT отмена не блокирует необходимое завершение PIO/FLUSH и не обещает rollback. Точный результат допуска и факт выдачи фиксируются в private data1880/1888; descriptor1792..1863 не пересекается с request/namespace/IDENTIFY scratch. Отказ допуска до READ/WRITE не считается аппаратной ошибкой и не останавливает общий ATA, поэтому такой отказ сам по себе не закрывает соседние namespaces. Аппаратный отказ после выдачи по-прежнему закрывает маршрут по прежнему контракту.

Собран TEMP/safe09-kernel-1119; build_state.validate подтвердил source fingerprint. EFI3038208 Б, SHA-256 5d24f5920c78180b2abf5f64a91409ec1d873d41c5f77b21829d19a0bbb95670; image SHA-256 6b6d63ca9bfed27ab2675de936115748d1b2544b557d6e27ff7c2204b1701fcb. Статически сверены descriptor offsets, full IDs/generations, parent link, range overflow, mask, lease, отсутствие OUT на ветвях отказа и ветви до/после выдачи. Python AST сборочной обвязки и staged diff проверены. Первая промежуточная сборка включала новый kernel gate до подключения драйвера; окончательная сборка выполнена после всех source-изменений. Испытания QEMU/K8/нативные runtime/физические не запускались. Исполнение revoke-during-IDENTIFY, работа соседа и отказная приёмка текущего кода не подтверждены. SAFE-09/KERNEL1.0 и PASS-статусы не менялись.

Созданы:

- src/kernel/core/связанный_портовый_вывод.gsl — 48 строк: kernel gate одной портовой команды по живой цепочке IPC и namespace.
- src/drivers/команда_устройства_с_билетом.gsl — 12 строк: гостевой descriptor sys116 и учёт факта выдачи.

Изменения относительно предыдущего feature-коммита (отчёты добавлены отдельно):

```
10	0	CHANGELOG.md
11	0	docs/architecture/BLOCK_DEVICE_CONTRACT.md
15	7	docs/architecture/safe09-passports/IMPLEMENTATION_MATRIX.md
12	1	src/drivers/platform_device.gsl
8	5	src/drivers/ата_постоянный_маршрут.gsl
12	0	src/drivers/команда_устройства_с_билетом.gsl
3	0	src/kernel/core/platform_runtime.gsl
48	0	src/kernel/core/связанный_портовый_вывод.gsl
2	0	tools/host/app_build.py
1	1	tools/host/build_impl.py
```
