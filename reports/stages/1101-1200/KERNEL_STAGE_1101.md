# Этап 1101 — USER metadata mutations

Статус: код собран, без исполнения и PASS.

1101 — написаны транзакционные USER CREATE пустого обычного файла, TRUNCATE до меньшей длины и RENAME в том же каталоге. Подготовка сохраняет новую и исходную 32-байтные записи в приватном контексте. COMMIT повторяет проверку kernel handle/owner/generation, сверяет исходную запись с диском и применяет изменение через прежний односекторный redo. Только после успешного COMMIT обновляются все активные снимки соответствующего directory sector; TRUNCATE обновляет размеры уже открытых экземпляров того же файла. Ошибка I/O/неожиданное изменение записи закрывает том. Потеря ACK подготовки, CLOSE и отзыв связанного права используют общую очистку транзакции.

Kernel directory capability расширено явной маской 96=READ32|MUTATE64. Sys104 third=0 сохраняет старую READ32 выдачу; third=32/96 выбирает допустимую маску по USER namespace. Namespace сопоставляет directory READ32 с READ, MUTATE64 с WRITE, полную96 с READ|WRITE. Новое изменяющее child authority не выводится из read-only parent; полный отзыв каталога учитывает обе маски и уничтожает потомков. Новых syscall нет. USER OPEN root принимает необязательные 8 байт rights32/96; OPEN_CHILD поддерживает явные права. CREATE/RENAME проверяют kernel MUTATE64, TRUNCATE — WRITE2.

CREATE9(parent, payload base8/ext3/kind0), TRUNCATE10(file, payload new_size), RENAME11(parent, payload old_base/old_ext/new_base/new_ext) возвращают приватный transaction ID, затем COMMIT5. CREATE не публикует промежуточный file handle. Имена валидируются до изменения, дубликат/неоднозначное имя и неизвестный тип отклоняются. Отсутствие свободной directory entry возвращает IPC_FULL. Для insertion в end marker проверяется следующий marker, чтобы не открыть скрытые старые записи. Физический entry locator закрепляется при OPEN_CHILD и не принимается от клиента. При shrink сохраняется вся выделенная FAT-цепь и проверяется целиком; READ не выходит за новую длину. RENAME сохраняет кластер, атрибуты и остальные метаданные записи.

Образ TEMP/safe09-kernel-1101 собран; build_state.validate сверил source fingerprint и образы без исполнения. EFI 2937344 Б, SHA-256 25da76dd4f49273337cc831197b8e8543ae87f8fbe7041cbf84e383fb41bd734; image SHA-256 2e054a38405101bc868fce35019d668637820140105b06d8ac6fa783f4ba116a. Встроенный USER GUP55304 Б, код51144, entry43678, SHA-256 fa3cdf6e986ad8cb8e4ccb979f0890a333095b4773099e0712f5e426f05602dc. Standalone GUP51208 Б, SHA-256 52357661bb1eb1408aed83235d08233ee3ae8a91811982956a1df52fc398be4c. Статически сверены выдача/attenuation/отзыв масок, область private staging, directory offsets, cache publication, API dispatch и staged diff; Python AST принят. QEMU/K8/нативные runtime/физические испытания не запускались.

Ограничения: CREATE пока только пустой обычный файл, без выделения кластеров и каталогов; TRUNCATE только уменьшает длину и не освобождает выделенную цепь; RENAME только в том же каталоге, без замены занятого имени. REPLACE, рост/выделение файла, runtime-активация доверенных пакетов и другие открытые механизмы сохраняются. Историческая приёмка root READ32 → child WRITE не подтверждает новый явный путь root96. Реальное исполнение новых операций/отказов ещё не проверено. Матрица содержит прежние 43 позиции, статус приёмки SAFE-09/KERNEL 1.0 не менялся.

Новый исходник src/services/пользовательские_метаданные.gsl — 175 строк, подготовка/commit/cache publication метаданных. Изменённые пользовательская_запись.gsl — 197 строк, пользовательский_том.gsl — 247, служба_пользовательских_файлов.gsl — 247.

Добавлено/удалено относительно предыдущего feature-коммита:

```
12	0	CHANGELOG.md
12	0	docs/architecture/FILE_SERVICE_CONTRACT.md
13	3	docs/architecture/safe09-passports/IMPLEMENTATION_MATRIX.md
15	6	src/kernel/core/platform_core.gsl
1	1	src/kernel/core/platform_runtime.gsl
2	2	src/kernel/core/пространства_хранения.gsl
10	1	src/services/пользовательская_запись.gsl
175	0	src/services/пользовательские_метаданные.gsl
1	1	src/services/пользовательский_том.gsl
30	7	src/services/служба_пользовательских_файлов.gsl
1	1	tools/host/app_build.py
```
