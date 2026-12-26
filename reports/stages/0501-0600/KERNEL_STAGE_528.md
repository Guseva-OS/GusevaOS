# Этап 528 — SAFE-05: атомарный отказ syscall 49 на PTE-дырке дескриптора

**Дата:** 21.11.2026  
**Статус:** PASS в целевом QEMU/CPL3-профиле `surface`; SAFE-05 остаётся открытым.  
**Предэтапный Office Git backup:** `{backup}` (`office/backup/stage-snapshots`).

## Какую проблему решаем

На этапе 527 проверен успешный 40-байтовый дескриптор syscall 49, пересекающий две отображённые PTE. Смежный отказной сценарий уже получал `IPC_BAD_POINTER`, когда последние 8 байт структуры попадали в незамапленную страницу, однако не было отдельной экранной проверки целевой области. Поэтому один только код отказа не доказывал, что до него не успела произойти частичная запись в framebuffer.

Если ядро начнёт рисовать, используя первые поля дескриптора до проверки всего диапазона, CPL3-приложение сможет оставить на экране частичный результат, хотя syscall завершится ошибкой. Это нарушит атомарность графической операции и сделает состояние кадра зависимым от порядка проверки полей.

## Подход и связи с другими механизмами

Перед ошибочным вызовом тест рисует в целевую точку `(680,300)` контрольный пиксель цветом `0x336699`. Затем задаёт первые четыре qword дескриптора в конце отображённой страницы, оставляя пятый qword в следующей незамапленной PTE, и вызывает syscall 49 в ту же точку. Ожидаются `IPC_BAD_POINTER` и сохранение sentinel. Host-приёмка проверяет код и маркеры CPL3, а QEMU-приёмка независимо читает итоговый framebuffer и сверяет пиксель с исходным цветом с учётом RGB/BGR GOP.

Проверка связывает полную проверку пользовательского диапазона и прав PTE с дескриптором syscall 49, полномочием вывода, framebuffer и host/QEMU-приёмкой. Если убрать sentinel или pixel-check, останется только проверка возвращаемого кода, и частичную запись можно будет пропустить.

## Результат

Свежая сборка и QEMU 11.1/q35/TCG/128 МиБ/1 CPU прошли. Дескриптор пересёк mapped/unmapped PTE, ядро вернуло `IPC_BAD_POINTER`, CPL3 продолжил выполнение, sentinel не изменился. Экран 1280×800 принят; fault-ов и остаточных ресурсов нет. Освобождено 20 страниц, release ledger также равен 20.

**SHA-256 образа:** `{sha}`.

## Проверка и границы

- `python -X utf8 -m py_compile tests/kernel/test_boot.py tools/host/platform_check.py` — PASS.
- `python -X utf8 tools/host/build.py --out TEMP/stage528-syscall49-hole-atomic --platform-case surface` — PASS.
- `python -X utf8 tests/kernel/test_boot.py --build TEMP/stage528-syscall49-hole-atomic --timeout 180` — PASS; в отчёте экрана есть `syscall49_descriptor_pte_hole_no_partial_write: verified`.
- Это один адресный профиль на 1 CPU; SMP, гонки PTE, полная K8-регрессия и весь SAFE-05 не закрыты.

## Файлы и строки

- `src/drivers/platform_surface.gsl` — 452 lines; GSL guest surface acceptance.
- `tests/kernel/test_boot.py` — 774 lines; QEMU framebuffer pixel acceptance.
- `tools/host/platform_check.py` — 3733 lines; host assertions on status, markers and cleanup.
- `docs/stages/KERNEL_STAGE_528.md` — 45 lines; this stage report.
- `docs/reports/control-center/SAFE-05-SYSCALL49-HOLE-ATOMIC-528.md` — 11 lines; CRM card report.
- `docs/roadmap/KERNEL_CHECKLIST.md` — 802 lines; current point, SAFE-05 summary and stage register.
- `docs/roadmap/KERNEL_ROADMAP.md` — 1 lines; current stage summary.
- `CHANGELOG.md` — 3392 lines; stage record.
- `TEMP/stage528-syscall49-hole-atomic/boot.log` — 142 lines; guest boot log.
- `TEMP/stage528-syscall49-hole-atomic/boot-report.json` — 668 lines; QEMU and screen acceptance report.
- `TEMP/stage528-syscall49-hole-atomic/platform-report.json` — 253 lines; platform acceptance report.
- `TEMP/stage528-syscall49-hole-atomic/build-report.json` — 202 lines; build report.
