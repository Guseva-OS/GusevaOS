# Этап 1104 — kernel runtime package catalog

Статус: код собран, без исполнения и PASS.

1104 — написан kernel-owned runtime catalog доверенных поколений: 128 записей, индексы256..383, кэш4096 frames (16 МиБ). Sys113 принимает136-байтный descriptor только с отдельным authority16384 «установка_доверенного_пакета». Снимается приватная копия descriptor в kernel scratch98368; весь USER диапазон проверяется, GUP копируется в отдельные kernel-owned frames и валидируется до публикации. Переключение записи использует expected_generation/CAS, неизменную name identity и floor поколения. То же поколение разрешено только с прежним attested GUP SHA256 и маской — для идентичного восстановления после перезапуска storage namespace. То же имя нельзя перенести в другой слот для обхода floor.

Sys114 отзывает запись без удаления floor/name/content identity. Sys115 выдаёт installer ограниченный112-байтный снимок метаданных без физических адресов. Обычный syscall63 принимает активные runtime-индексы и запускает копию GUP существующим CPL3 lifecycle; числа потоков/компонентов и argv не расширены. При отзыве/выходе SYSTEM namespace новые запуски закрыты, p_poll освобождает cache frames, сохраняя tombstone. При отказе подготовки новый кэш возвращается, прежняя запись не публикуется частично; после переключения старый кэш освобождается. Уже запущенные компоненты имеют отдельные code/data frames, не исполняют kernel cache напрямую.

State вырос с81920 до102400 Б (+20 КиБ); таблица81984..98367 и scratch98368..98503 отделены от boot records, namespace, linked IPC и file escrow. PMM получил внутренний ограниченный contiguous helper до260 страниц для GUP; прежний DMA-вызов остаётся wrapper с прежним максимумом64. Формат component authority registry не менялся, известный диапазон маски расширен до32768; installer-bit запрещён в authority публикуемого runtime-пакета, чтобы не делегировать установку через сам пакет.

TEMP/safe09-kernel-1104 собран; build_state.validate сверил source fingerprint и образы без исполнения. EFI2949120 Б, SHA-256 b515573061dbf0e47b3aef7f6bedd1eb17a0038e3aa4ac385076b6ea155878c4; image SHA-256 0a0b91019ecc46eb9aee753414ccde500c9c8117064d7e2028460ae5791262ca. GSL/C/Clang сборка завершена; Python AST и staged diff приняты. Статически сверены диапазоны state/USER, PMM accounting/rollback, границы масок, namespace lifecycle, поколения и source copy в p_spawn. QEMU/K8/нативные runtime/физические испытания не запускались.

Ограничения: installer-bit пока никому не выдан; CPL3 verifier/loader ещё не вызывает эти механизмы. Kernel SHA поля — attestation доверенного installer, не вычисленная ядром криптографическая проверка. Подпись/ключи/зависимости должны проверяться CPL3 до вызова; произвольный GUP и его hash сами доверия не дают. Межзагрузочная политика поколений остаётся обязанностью durable SYSTEM store/boot policy; kernel floor существует в пределах загрузки. Механизм публикации и frame cleanup пока подтверждён только сборкой/статикой. SAFE-09/KERNEL 1.0 и состав43 критериев не менялись.

Новый исходник src/kernel/core/доверенный_каталог_исполнения.gsl — 208 строк. Назначение: immutable cache, публикация/отзыв/query и проверка live namespace для запуска.

Добавлено/удалено относительно предыдущего feature-коммита:

```
12	0	CHANGELOG.md
12	0	docs/architecture/FILE_SERVICE_CONTRACT.md
12	2	docs/architecture/safe09-passports/IMPLEMENTATION_MATRIX.md
1	1	src/kernel/arch/x86_64/platform_codegen.py
3	3	src/kernel/core/components.gsl
12	1	src/kernel/core/kernel.gsl
1	1	src/kernel/core/lifecycle.gsl
2	1	src/kernel/core/platform_core.gsl
17	4	src/kernel/core/platform_runtime.gsl
208	0	src/kernel/core/доверенный_каталог_исполнения.gsl
1	1	tools/host/build_impl.py
1	1	tools/host/component_policy.py
```
