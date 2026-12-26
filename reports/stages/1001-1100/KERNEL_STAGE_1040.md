# Этап 1040 — SAFE-09 / FS-01: kernel file-capability rights matrix

**Статус: ограниченный UP/QEMU PASS.** Проверен kernel resolver действующей file capability на живом OPEN/READ маршруте. SAFE-09 критерий 3 стал лучше покрыт, но остаётся частичным; SAFE-09 не закрыт.

## Что сделано

В `fs01_kernel_file_read_authorize` добавлена проверка в контексте живого IPC ticket:

- syscall 102 с `READ` возвращает ID открытого объекта;
- syscall 102 с `WRITE` и `READ|WRITE` сверяется с фактической выданной маской capability; для профиля этапа с маской `READ` оба запроса отклонены ядром;
- syscall 101 отклоняет выдачу capability с пустой маской и с неизвестным битом `4` (`IPC_BAD_MESSAGE`).

Обычный READ продолжается только если все результаты совпали с ожиданиями. При несоответствии FS-01 отказывает fail-closed до attach буфера и чтения данных. Для чужого sender сохраняется исходный отказ `IPC_STALE`. В host acceptance отчёт теперь называет оба фактически требуемых маркера, а не только lifecycle.

## Проверка

Снимок перед этапом: Office Git `1a91377b1037668145803352c866bef0fee129cc`.

Сборка:

```powershell
python -X utf8 tools/host/build.py --platform-case blk-route --platform-count 4 --blk-request-count 1 --blk-request-lba 0 --blk-fixture-sectors 66581 --blk-repeat-requests 4 --blk-fs-multicluster --blk-fs-open-path-test --blk-fs-kernel-cap-matrix --out TEMP/stage1040-file-cap-rights
```

QEMU:

```powershell
python -X utf8 tools/host/qemu_acceptance.py --build TEMP/stage1040-file-cap-rights --timeout 90
```

Результат: сборка успешна; QEMU 11.1 q35/TCG, UP/128 MiB, `result=PASS`, `cpu_halted=true`. UART содержит `FS01_KERNEL_CAP_RIGHTS_MATRIX_PASS`, `FS01_KERNEL_CAP_READ_ISOLATION_PASS`, `FS01_OPEN_PATH_READ_PASS`, `BLK_ROUTE_PASS`, `PLATFORM: faults=0`, `KERNEL: halt`. Запущено 4 CPL3-компонента, возвращено 160 страниц.

QMP зафиксировал 11 чтений / 5,632 Б, 0 записей и 0 Б записей. Fixture SHA-256 до и после совпал: `7e5aa509865198a5b41412ef790bf732027452c07f5c413a357f56be42dedccc`. EFI: 2,163,712 Б; диск: 17,825,792 Б. Итоговый образ SHA-256: `bbca5875113ac741b031a16a8af310de54ce07c0207a3b54d2b2207e430870d4`.

Дополнительно `python -m py_compile tools/host/platform_check.py` и `git diff --check` завершились без ошибок. Первый повтор QEMU после изменения host verifier был корректно отклонён как stale build; образ пересобран, затем QEMU PASS подтверждён на актуальном fingerprint.

## Границы

Это один объект и один владелец в UP/QEMU профиле. Проверка не вводит kernel-owned классификацию runtime системных объектов: тестовая FS-01 всё ещё владеет объектным ID. Поэтому не доказан SAFE-09 критерий 1 (защита от create/replace/truncate/rename системных объектов). Для критерия 3 остаются несколько владельцев и объектов в одной матрице, дополнительные interleavings и полная K8. Не проверялись SMP, физический носитель и физическое оборудование.

## Файловая ведомость

Изменены `src/services/fs01_файловая_служба.gsl`, `src/kernel/core/platform_acceptance.gsl`, `tools/host/platform_check.py`, `docs/architecture/FILE_SERVICE_CONTRACT.md`, `docs/roadmap/KERNEL_CHECKLIST.md`, `docs/roadmap/KERNEL_ROADMAP.md`, `CHANGELOG.md`. Созданы этот отчёт и `docs/reports/control-center/SAFE-09-FS01-KERNEL-CAP-RIGHTS-1040.md`. Точные числа строк изменений относительно предэтапного снимка перечислены в Control Center отчёте. Артефакты сборки и QEMU сохранены в `TEMP/stage1040-file-cap-rights/`.
