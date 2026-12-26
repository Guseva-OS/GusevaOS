# Этап 1001 — запуск служб через syscall 63

**Статус:** ограниченный UP/QEMU PASS. **SAFE-09 остаётся открыт.**

## Изменение

Диспетчер графа загрузки теперь запускает узлы доверенного каталога через syscall 63. Он формирует закрытый 40-байтовый дескриптор в собственной CPL3-странице данных; пакет, binding и alias передаются ядру, список аргументов в этом профиле пустой. Ядро копирует descriptor до публикации ребёнка в runnable. Это соединяет путь загрузки служб с атомарным механизмом syscall 63, принятым на этапе 999.

Host-приёмка теперь учитывает профиль `порядок-загрузки` как создающий runtime-компоненты: PMM сверяется по живой bitmap и физической карте, а не с boot-only ожиданием одной страницы.

## Проверка

- Сборка: `python tools/host/build.py --platform-case порядок-загрузки --out TEMP/stage1001-service-start-syscall63` — SUCCESS.
- QEMU: `python tools/host/qemu_acceptance.py --build TEMP/stage1001-service-start-syscall63 --timeout 120` — PASS; QEMU 11.1, q35/TCG, UEFI, UP, 128 MiB.
- Гостевой граф: три CPL3-компонента созданы, обе READY-передачи подтверждены; зависимость готова до зависимого узла при обратном порядке записей манифеста.
- Итог: `KERNEL: halt`, faults=0, три компонента повторно собраны, 42 страницы освобождены, capabilities/IPC requests/device leases/object references=0, private mapping verification=true; PMM bitmap и регионы сверены.
- Образ SHA-256: `da87344e0efa0e860033965ac5ba6c5f007dd207a145326245f9b114b627bbb9`.
- Артефакты: `TEMP/stage1001-service-start-syscall63/boot-report.json`, `platform-report.json`, `pmm-report.json`, `boot.log`.

## Границы

Профиль подтверждает запуск доверенных узлов графа через syscall 63 и READY handshakes. Он не перезапускает FS-01 после отказа, не проверяет замену её service route или stale generation при живых BLK/ATA и соседнем CPL3. Поэтому SAFE-09 не закрыт; этот интеграционный сценарий остаётся следующим критерием. Это один связный запуск, без отдельного этапа на каждый вариант поля или отказа.

Предэтапный Office Git snapshot: `6587293e5037a79c44a3cd2b621f8703db6a2ed6` (`backup/stage-snapshots`).

## Файлы этапа

- `src/services/диспетчер_загрузки.gsl` — запуск доверенных служб через syscall 63; 9 строк добавлено.
- `tools/host/qemu_acceptance.py` — runtime-PMM приёмка профиля графа; 1 строка добавлена.
- Созданы этот отчёт и `docs/reports/control-center/SAFE-09-STARTUP-SYSCALL63-1001.md`.
- Обновлены `CHANGELOG.md`, `docs/roadmap/KERNEL_ROADMAP.md`, `docs/roadmap/KERNEL_CHECKLIST.md`.
