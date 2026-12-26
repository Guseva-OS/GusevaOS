# Этап 1099 — доверенный USER storage route

Статус: код собран, без исполнения и PASS.

1099 — USER-служба встроена в EFI и доверенный каталог syscall63 как пакет 17 с единственным специальным правом file_object (8192), без admin/start/stop. Kernel проверяет GUP перед публикацией. Bridge дополнен парой pointer/size 496/504, прежние APIC/storage поля не сдвинуты. Каталог занимает 61440..61847 и не пересекает boot policy с 62016. Существующий граф READY из 9 компонентов не расширен.

Существующий гостевой storage controller получил отдельный USER read-only режим: авторизованный контроллер передаёт GUSERCTL, полный client ID и прежний 64-байтный resource/range/binding descriptor. Он запускает доверенные ATA/BLK/USER пакеты, связывает lifecycle, выдаёт leases/SEND, регистрирует namespace class USER с правами READ и конкретным client, затем сверяет bootstrap всей цепочки. Класс не принимается от файлового клиента. В USER-режиме пересылаются только mount/status; method5 возвращает фактический client-owned SEND и namespace для разрешённой передачи клиенту. STOP/ошибка отзывают namespace и останавливают зависимые компоненты. SYSTEM-режим сохраняет прежний формат и команды.

Образ TEMP/safe09-kernel-1099 собран; build_state.validate сверил source fingerprint и образы без исполнения. EFI 2921984 Б, SHA-256 799c61fc9b319cc703f0fefbbb2af70303ed5bf1535f623926d4ca461d3b4425; image SHA-256 3df95a7a6d7eea67b0d3b2e462c0069d2ccd0bfc274dab0a745ddce3c00c2b30. Встроенный USER GUP 42776 Б, код 38616 Б, entry 32681, SHA-256 5de0b577f4624f3edc88f6eb50a5ed9f588f607d84c9caf98dd115f28d44d370; controller GUP 16928 Б, SHA-256 ccd9efc7b8562bb0225b39f58428e1439717bb94d3821a5cf793296fd01c5f98. Статически сверены pointer/size/catalog rights, полный client ID, namespace mask/range, конфигурационные поля и staged diff; Python исходники разобраны AST. QEMU/K8/нативные runtime/физические испытания не запускались.

Ограничения: USER configuration написана как явный протокол доверенного контроллера; автоматический выбор клиента/пользовательского раздела readiness supervisor пока не реализован. Действующая загрузочная JSON-политика SYSTEM выключена по умолчанию и не менялась. Два независимых ATA-драйвера для одного primary-master ресурса не считаются совместно работающими; совместный backend/мультиплексирование не заявлены. Запись/CRUD, приёмка и остальные пробелы остаются открыты. Включение в каталог и сборка не являются доказательством mount/READ или физического I/O.

Новых исходников нет. Изменённый диспетчер — 234 строки. Новые документы — только этот обязательный отчёт этапа и его копия CRM.

Изменения относительно предыдущего feature-коммита:

```
10	0	CHANGELOG.md
9	1	docs/architecture/safe09-passports/IMPLEMENTATION_MATRIX.md
3	3	src/kernel/arch/x86_64/platform_codegen.py
6	2	src/kernel/core/platform_acceptance.gsl
36	13	src/services/диспетчер_системного_хранилища.gsl
1	0	tools/host/build_impl.py
```
