# Этап 1082 — отдельная CPL3-служба системных пакетов

Статус: код написан и собран; исполнения и приёмки не было. SAFE-09 открыт.

1082 — общие BLK/redo действия вынесены без изменения семантики в блоки_и_журнал.gsl (320 строк). Написана самостоятельная служба_системных_пакетов.gsl (165 строк), отдельный user_main CPL3: controller из startup argv, bootstrap с выданным BLK SEND, mount/status/явный init, последовательная передача manifest+Ed25519+GUP1 через grants до 4064 байт, публикация, abort и stop. Сессии поколенческие, ограничены временем; потеря ACK BEGIN/CHUNK завершает сессию; при отказе free ссылка на upload сохраняется до повтора. Приём не разыменовывает адреса клиента, grant отсоединяется после копирования. Для приватного upload добавлен путь публикации без второй мегабайтной копии в 2 МиБ куче. В kernel dispatch добавлен syscall 106, проверяющий только собственный полученный IPC ticket по существующему gate sender/generation/cancel/deadline. Он не выдаёт полномочий и не останавливает начатую операцию устройства.

Служба собирается штатным build_component_package.py с --data-pages 1 --stack-pages 4: GUP1 57560 байт, code 57496, entry 55319, SHA-256 8a870ec9dd1ba4f60acc2d1c7327decba9a097cd70dcfbcea68680117b1518be. Сборка ядра/образа TEMP/safe09-kernel-1082 завершилась build_status=success; source fingerprint и хеши EFI/image сверены через build_state.validate без запуска ОС. EFI 2229760 байт, image SHA-256 75f784757405ea665ae13e95ab79a5fd026bde206b2812e398ffc04771034047. Kernel GSL/Clang syntax-only exit 0; Clang выдал 1393 предупреждения о скобках сгенерированных сравнений. Прежняя FS также пересобрана после выделения shared модуля. QEMU/K8/векторы криптографии/физические испытания не запускались. Служба ещё не включена в boot catalog/порядок запуска, постоянный аппаратный BLK/ATA runtime и kernel system namespace/authority остаются незавершёнными. Не заявляется сквозная отмена публикации до каждого вложенного I/O. Приёмка и KERNEL 1.0 не изменены.

## Изменённые файлы

Добавленные/удалённые строки относительно предыдущего коммита реализации:

```
5	0	CHANGELOG.md
5	1	docs/architecture/safe09-passports/IMPLEMENTATION_MATRIX.md
8	0	src/kernel/core/platform_runtime.gsl
1	319	src/services/fs01_файловая_служба.gsl
320	0	src/services/блоки_и_журнал.gsl
27	4	src/services/системный_каталог.gsl
165	0	src/services/служба_системных_пакетов.gsl
9	3	tools/host/app_build.py
```

Это запись выполнения, не расширение критериев SAFE-09.
