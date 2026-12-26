# Этап1111 — каноническая запись redo

Статус: код собран, без исполнения и PASS.

1111 — исправлена каноническая сериализация общего односекторного redo. Раньше после записи полного payload sector в scratch3072 оставались его байты; writer заменял только заголовок descriptor/COMMIT, а recovery требовал нулевые хвосты. Теперь перед формированием каждого из двух records обнуляется весь512-байтный сектор. Descriptor имеет нули с56, COMMIT с64; payload/home sector2048 не стирается. Формат v1, контрольные суммы, поля, порядок WRITE/FLUSH/replay/cleanup и граница одного сектора не расширены.

Общий BLK helper больше не пишет диагностические поля3600..3656, если их абсолютный диапазон пересекает входной WRITE либо выходной READ сектор. В частности, WRITE с buffer=data+3584 не портится до копирования в transfer page. Учитывается пересечение абсолютных адресов, а не только равенство базовых указателей. Сектор не может перекрывать первые2048 Б transport state; проверка и арифметика конца выполняются до диагностических записей/выделения/I/O. При недопустимом буфере также не записывается checkpoint1976. Монотонный request ID и прежний linked ticket сохраняются.

TEMP/safe09-kernel-1111 собран; build_state.validate сверил source fingerprint и образы без исполнения. EFI3019264 Б, SHA-256 6a2b0a44cbee799c9318d4f44d12b178c1aff4a1cbf80fe2a48df9f8501367f4; image SHA-256 2bfc055fc65d021716d1754cd57cb5b76d866f5165670e3f53c88fbc268a66a2. GSL/C/Clang и staged diff завершены; статически сопоставлены writer и recovery offsets, scratch ranges и границы buffer. QEMU/K8/нативные runtime/физические испытания не запускались. Исправление обнаружено чтением кода, не новым отказным испытанием; runtime recovery и сохранность после прерываний ещё не подтверждены. SAFE-09/KERNEL1.0 и PASS-статусы не менялись.

Новых исходников нет. Изменения относительно предыдущего feature-коммита:

```
8	0	CHANGELOG.md
8	0	docs/architecture/FILE_SERVICE_CONTRACT.md
12	6	docs/architecture/safe09-passports/IMPLEMENTATION_MATRIX.md
18	8	src/services/блоки_и_журнал.gsl
```
