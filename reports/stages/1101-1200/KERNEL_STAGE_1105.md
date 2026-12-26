# Этап 1105 — доверенный CPL3 loader

Статус: код собран, без исполнения и PASS.

1105 — написан CPL3-загрузчик доверенного SYSTEM-пакета: export BEGIN/CHUNK/CLOSE, приватный snapshot, owner-issued отдельная транспортная страница, проверка namespace, canonical manifest, SHA-256, Ed25519, boot key policy и поколений прямых зависимостей из фактического kernel catalog. Только проверенный snapshot передаётся syscall113. Sys115 получил ограниченный поиск по SHA-256 имени (index0, прежний output112), без раскрытия kernel pointers. Общая операция копирования stream вынесена из SYSTEM frontend в гостевую библиотеку.

Очистка удерживает ссылки при отказе close/revoke/unmap/free и повторяется до следующей загрузки. Успешная публикация сохраняется отдельно от результата очистки, чтобы ошибка очистки не скрывала совершённое действие. Загрузчик включён в сборку readiness controller с common VA layout и allocator metadata1936; boot-вызов и installer authority пока не включены. Обратные зависимости runtime catalog ещё требуют реализации до включения обновлений.

Сборка TEMP/safe09-kernel-1105 завершена, source fingerprint и образы сверены build_state.validate без исполнения. EFI3007488 Б, SHA-256 f08d30bf42c8b24f3716cc71c07a1ed06d5c2b7896a1a172d09c6c0643fb11d5; image SHA-256 d3d8e4ac56d9b1271c0920093d4871187e87f0bde336b73e7a98f861b82bdf48. Standalone readiness GUP73416 Б, SHA-256 13291caeb7d60b05dc51d71607245654ea74a978e710b69bbbf9e6b45fd754cf. Проверены GSL/C/Clang компиляция, Python AST, diff и расположение scratch/heap/page. QEMU/K8/нативные runtime/физические испытания не запускались. Исполнение/активация пакета и приёмка SAFE-09 не заявлены; состав43 позиций и готовность KERNEL1.0 не менялись.

Новые исходники:

- src/services/загрузчик_доверенного_пакета.gsl: 169 строк.
- src/services/поток_снимка_пакета.gsl: 20 строк.

Изменения относительно предыдущего feature-коммита:

```
8	0	CHANGELOG.md
6	0	docs/architecture/safe09-passports/IMPLEMENTATION_MATRIX.md
20	4	src/kernel/core/доверенный_каталог_исполнения.gsl
169	0	src/services/загрузчик_доверенного_пакета.gsl
20	0	src/services/поток_снимка_пакета.gsl
0	19	src/services/служба_системных_пакетов.gsl
7	3	tools/host/app_build.py
```
