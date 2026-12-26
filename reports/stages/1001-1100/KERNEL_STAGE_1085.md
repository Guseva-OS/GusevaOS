# Этап 1085 — kernel namespace томов

Статус: код написан и собран, исполнения и приёмки не было. SAFE-09 открыт.

1085 — написан пространства_хранения.gsl (179 строк), kernel namespace в отдельной защищённой странице state 73728..77823 после IPC08. До 32 записей, UID не повторяется. Syscall 107 (admin) принимает 80-байтный снимок version/owner/backend/device/start/end/class/rights/client/device-key; 108 выдаёт описание только admin/owner/backend/device с preflight всего RW/User/NX-диапазона; 109 отзывает запись. Перекрытия на одном стабильном device key запрещены. При отзыве/выходе участника file caps уничтожаются, refs снимаются, запись сохраняется в карантине. Повторное назначение возможно только для того же key/интервала/класса и с новым UID; SYSTEM нельзя понизить до USER. Тип не берётся из метки FS. Обычные file/directory handles выдаются/resolve только для USER namespace, назначенного этой FS и этому клиенту, с подмножеством прав; SYS не публикуется через обычный файловый путь. CLOSE сохраняет путь очистки. Маска USER namespace может отдельно разрешить WRITE, без снятия защиты SYS.

Старая базовая арена и IPC08 не перемещены; static BSS увеличен с 73728 до 77824 Б. Layout/AST проверены статически. Образ TEMP/safe09-kernel-1085 собран, build_state.validate подтвердил source fingerprint и EFI/image без исполнения. EFI 2255360 Б, image SHA-256 b19d31cfb49cc917a75b2336aaf71600bfb5f761788b7790155df34d4f780406. Испытания QEMU/K8/физические не запускались. Важное незавершённое подключение: старый незарегистрированный тестовый том теперь закрыт; доверенный bootstrap должен зарегистрировать его и передать возвращённый handle. Нет небезопасного fallback на прежнюю самоклассификацию FS. BLK/ATA пока не проверяют kernel namespace при каждом I/O, boot wiring и CRUD пользовательского тома ещё не завершены. Эта промежуточная сборка не доказывает сохранение прежних положительных FS-сценариев. SAFE-09/приёмка KERNEL 1.0 не изменены.

## Файлы

Новый исходник src/kernel/core/пространства_хранения.gsl — 179 строк. Добавлено/удалено относительно предыдущего коммита реализации:

```
5	0	CHANGELOG.md
7	0	docs/architecture/FILE_SERVICE_CONTRACT.md
6	2	docs/architecture/safe09-passports/IMPLEMENTATION_MATRIX.md
1	1	src/kernel/arch/x86_64/platform_codegen.py
16	11	src/kernel/core/platform_core.gsl
8	0	src/kernel/core/platform_runtime.gsl
179	0	src/kernel/core/пространства_хранения.gsl
1	1	tools/host/build_impl.py
```
