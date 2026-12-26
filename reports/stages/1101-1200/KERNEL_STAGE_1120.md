# Этап1120 — живой full ID на файловой границе

Статус: код собран, без исполнения и PASS.

1120 — файловая граница kernel перестала распознавать успешный sender по порядковому сравнению с IPC_LIMIT. p_file_ticket_active сначала проверяет полный generation-qualified ID и p_proc state через существующий пространство_участник_жив. Завершившийся компонент, чья запись ещё удержана ссылками, не получает новый допуск. Deadline/error проверяются только при живом sender; ancestry проверяется только если result по-прежнему равен этому sender. Исходная ошибка не используется как ID и не переходит в арифметику request index; удержанный zombie получает IPC_PEER_CLOSED.

Выдача file/directory/child capability (sys101/104/105) и resolve (sys102) используют тот же критерий живого full ID вместо less(caller,IPC_LIMIT). Это также сохраняет исходные ошибки родительской цепочки, вместо попытки рассматривать их как владельца и заменять последующим отказом namespace/cap lookup. CLOSE (sys103) намеренно сохраняет p_file_ticket_sender: допустим удержанный полный ID отправителя для очистки, но проверяется реально существующий слот, а не числовая граница кодов ошибок. Фоновый issuer-reap с ticket0, полномочия, wire layouts, квоты и поколения не менялись.

Собран TEMP/safe09-kernel-1120; build_state.validate подтвердил source fingerprint. EFI3038720 Б, SHA-256 93d9b21937515e78ec12fb43c4425c0800a6340d9435c5a3e264d28b7a6f4a0a; image SHA-256 40a824cc0e717b8ab3b605d9dca1930146b3cebbcddfc5df790efc06c086fd90. Статически сверены шесть границ sender/active/issue/directory/child/resolve/close, сохранение ошибок и порядок до request-table/cap access; staged diff проверен. Испытания QEMU/K8/нативные runtime/физические не запускались. Исполнение owner-exit, nested cancellation и cleanup текущей сборки ещё не подтверждено. SAFE-09/KERNEL1.0 и PASS-статусы не менялись.

Новых исходников нет. Изменения относительно предыдущего feature-коммита (два отчёта добавлены отдельно):

```
8	0	CHANGELOG.md
16	10	docs/architecture/safe09-passports/IMPLEMENTATION_MATRIX.md
22	7	src/kernel/core/platform_core.gsl
```
