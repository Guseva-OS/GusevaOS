# Этап1115 — поколения redo

Статус: код собран, без исполнения и PASS.

1115 — общий односекторный redo writer перестал записывать постоянное generation=1. Ненулевое поколение резервируется из монотонного BLK request counter1960 до первого I/O, затем записывается в descriptor и COMMIT и включается в обе контрольные суммы. Нового поля data, стороннего генератора, Host-источника или syscall нет. При недостатке запаса16 request IDs транзакция отвергается до дискового I/O; wrap к0 не допускается. Этот запас покрывает текущую сериализованную последовательность записи/проверки/очистки.

Recovery v1 сохраняет чтение прежнего поколения1, принимает допустимое ненулевое поколение и требует точного совпадения descriptor/COMMIT вместе с прежними home/payload LBA, checksum, нулевыми хвостами и полным payload. Только после проверки records и сектора данных локальный counter поднимается до подтверждённого generation перед replay. Диагностический orphan-путь вычисляет checksum с прочитанным generation, не с константой1.

Это идентичность попыток в сериализованном потоке, не новая межзагрузочная anti-rollback гарантия. После чистого журнала и полного перезапуска экземпляра counter может начаться заново; защита durable поколений SYSTEM-пакетов по-прежнему обеспечивается их отдельной политикой и подписанным каталогом. Порядок WRITE/FLUSH/replay, формат v1 и граница одного сектора не расширены. Обычная file object generation в FSW1 не подменена journal generation.

TEMP/safe09-kernel-1115 собран; build_state.validate сверил source fingerprint и образы без исполнения. EFI3030016 Б, SHA-256 5798826f2a35e5e267b44c92ce67ad07368e651232d7d1c9a910ddf254c79bd8; image SHA-256 914b4995f90fb01b5cd8994243d300ceddd6ceb4be74fd525b83982aa71e975d. GSL/C/Clang и staged diff завершены; статически сопоставлены writer/recovery checksum, generation domain, reservation до I/O, exact matching и high-water после validation. QEMU/K8/нативные runtime/физические испытания не запускались. Исполнение текущего recovery, исчерпание и физическая долговечность ещё не подтверждены. SAFE-09/KERNEL1.0 и PASS-статусы не менялись.

Новых исходников нет. Изменения относительно предыдущего feature-коммита:

```
10	0	CHANGELOG.md
10	0	docs/architecture/FILE_SERVICE_CONTRACT.md
12	4	docs/architecture/safe09-passports/IMPLEMENTATION_MATRIX.md
17	8	src/services/блоки_и_журнал.gsl
```
