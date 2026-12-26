# Этап 1096 — capacity вне секторного scratch

Статус: код собран, без исполнения и PASS.

1096 — исправлено перекрытие capacity с секторным scratch: поле 2208 попадало внутрь READ-буфера 2048..2559, и полученный сектор мог затереть ёмкость до следующего I/O. FS, SYSTEM-служба, общий block helper и проверка home LBA используют свободное поле 1952, вне секторных буферов и отдельно от heap head/lock 1936/1944 и sequence 1960. Kernel diagnostic читает новое поле реального FS-компонента; одноимённые смещения других компонентов не изменены.

Образ TEMP/safe09-kernel-1096 собран, build_state.validate сверил source fingerprint и образы без исполнения. EFI 2874368 Б, SHA-256 7d8c8bf80282ae97721e60dc72140040fa0cd236309adc73c62aa545ff32d724; image SHA-256 dbe925a1773c3c6c3e24ad84977a87c25d90858a63fd39dcee6ba0f72de0e2b4. GUP FS 129136 Б, код 129072, entry 83157, SHA-256 f333dae21886e9e5e9e6ca0b1c7b880952d6a3266d4ea21ede22d7136556ab05. Статически сверены все capacity обращения затронутых служб и непересечение с scratch/allocator. QEMU/K8/физические испытания не запускались. Исправление адресного конфликта не является доказательством работы всего I/O; SAFE-09/приёмка KERNEL 1.0 не менялись.

Новых исходников нет. Добавлено/удалено относительно предыдущего коммита:

```
6	0	CHANGELOG.md
7	0	docs/architecture/FILE_SERVICE_CONTRACT.md
5	0	docs/architecture/safe09-passports/IMPLEMENTATION_MATRIX.md
1	1	src/kernel/core/platform_acceptance.gsl
3	3	src/services/fs01_файловая_служба.gsl
3	2	src/services/блоки_и_журнал.gsl
2	2	src/services/служба_системных_пакетов.gsl
```
