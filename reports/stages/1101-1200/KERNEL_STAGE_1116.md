# Этап1116 — постоянный storage restart/recovery

Статус: код собран, без исполнения и PASS.

1116 — постоянный storage controller получил supervision собственного namespace и явную доверенную команду6 restart+recovery. В рабочей фазе2 sys108 проверяет текущий namespace без дополнительного read_system_stats authority. После его quarantine/revoke/owner/backend/device exit контроллер переходит в фазу3, очищает остаток и повторяет cleanup в основном цикле. Статус больше не остаётся фазой2 после недействительного namespace. Фаза2 по-прежнему означает настроенный маршрут, не универсальный READY всех приложений.

Method6 принимается только от прежнего полного root ID по активному ticket, value0/payload0, в фазах2/3. Сначала отзывается старый namespace и подтверждается STOP/wait детей/cleanup; только после этого обычный CPL3 lifecycle создаёт новый ATA→BLK→FS маршрут. Используются сохранённые package IDs, class/rights/client/device/range/bindings; команда не принимает их замену. Затем вызывается именно MOUNT/recovery2, а не empty INIT. Успех0 возвращает новый namespace в extra; SEND клиенту/экспортёру выдаётся прежним method5. Старые handles/namespace/каналы не объявляются восстановленными.

Неуспешная очистка запрещает новый запуск. Неуспех создания или recovery оставляет фазу3 и cleanup; соседние компоненты не останавливаются этим контроллером. Потеря подтверждения успешного restart, как и исходного configure, отзывает новый маршрут вместо скрытой публикации. Перезапуск не выполняется автоматически; default disabled storage и boot policy не менялись. Точное состояние неизвестного физического I/O и долговечность по-прежнему определяются BLK/ATA/recovery контрактом, а не возвратом управления supervisor.

TEMP/safe09-kernel-1116 собран; build_state.validate сверил source fingerprint и образы без исполнения. EFI3030528 Б, SHA-256 8b15afb92b0acec7296b77177029f187d5058150cdc6790e205ff0cf367aa0d5; image SHA-256 9906005e46788d41ddccd9ab5fedf458740a62c59b151e3cf1e112b2a399a170. GSL/C/Clang и staged diff завершены; статически сверены full-ID authorization, payload gates, сохранённая конфигурация, namespace-first teardown, запрет create до cleanup, связанный root ticket и lost ACK. QEMU/K8/нативные runtime/физические испытания не запускались. Исполнение fail→cleanup→restart→recovery и работа соседа ещё не подтверждены. SAFE-09/KERNEL1.0 и PASS-статусы не менялись.

Новых исходников нет. Изменения относительно предыдущего feature-коммита:

```
10	0	CHANGELOG.md
10	0	docs/architecture/FILE_SERVICE_CONTRACT.md
13	5	docs/architecture/safe09-passports/IMPLEMENTATION_MATRIX.md
39	2	src/services/диспетчер_системного_хранилища.gsl
```
