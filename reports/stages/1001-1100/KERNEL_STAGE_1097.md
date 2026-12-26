# Этап 1097 — постоянная USER-служба чтения

Статус: код собран, без исполнения и PASS.

1097 — написана отдельная постоянная CPL3-служба USER-тома: bootstrap от контроллера сверяет class/owner/backend/range/client с kernel namespace; mount читает настоящий FAT32 BPB, цепочки и каталог без fixture-сигнатур. Root OPEN и OPEN_CHILD выдают kernel sys104/105 capabilities; READ и ENUMERATE повторно разрешают право после I/O и перед copy-out; CLOSE использует sys103. Сохраняются полные owner ID, поколения объектов, ledger, приватные снимки каталогов и полный staging до отображения выходного grant. READ принимает только ограниченный диапазон; ENUMERATE возвращает имя/тип/размер, не физические адреса. Все вложенные READ привязаны к входящему parent ticket.

Пределы прежнего профиля: 512 Б/сектор, один сектор/кластер, до 8 кластеров файла, до 2 кластеров каталога, два уровня каталогов, ASCII 8.3. BPB отвергается при неподдерживаемой версии/выборе active FAT; проверяются границы, циклы, зарезервированные значения и длина цепочки. Повторный mount при пустом ledger освобождает локальные object slots, сохраняя поколения. Ошибка I/O/detach закрывает доступ. Автоформатирования и записи в этой службе нет.

GUP собран: 38424 Б, код 38360 Б, entry 32681, SHA-256 508d8d5fa06c1ff26c31d9b3d413b447ade0ae02abc44afa0bbf9598e23d8faa. Общий образ TEMP/safe09-kernel-1097 собран; build_state.validate сверил source fingerprint и образы без исполнения. EFI 2874368 Б, SHA-256 891c7dafd8148be2432b5834761bc9862c1acd50f3f4d78a3f7449a25561871f; image SHA-256 0bd9d94c83940d515f0fc3c7aae3305c859d321581fd81279582ecda89c96535. Статически сверены размещение context/ledger/staging, kernel authority, границы BPB/FAT и app_build preludes. QEMU/K8/нативные runtime/физические испытания не запускались.

Ограничения: USER-служба пока собрана отдельно, без включения в boot catalog/доверенного контроллера USER provisioning. CREATE/REPLACE/TRUNCATE/RENAME/WRITE/COMMIT не реализованы в ней. При потере ACK выданное право сохраняется в pending ledger и очищается по следующему разрешённому клиентскому билету либо при отзыве namespace/exit; немедленный возврат после потери последнего клиентского запроса пока не гарантирован. Это известный пробел lifecycle, не PASS. Приёмка и готовность SAFE-09/KERNEL 1.0 не менялись; в матрице прежние 43 позиции.

Новые исходники: src/services/пользовательский_том.gsl — 229 строк; src/services/служба_пользовательских_файлов.gsl — 189 строк. Первый хранит ограниченные объекты/FAT/ledger и copy-out; второй обслуживает IPC.

Добавлено/удалено относительно предыдущего feature-коммита:

```
10	0	CHANGELOG.md
12	4	docs/architecture/safe09-passports/IMPLEMENTATION_MATRIX.md
229	0	src/services/пользовательский_том.gsl
189	0	src/services/служба_пользовательских_файлов.gsl
6	3	tools/host/app_build.py
```
