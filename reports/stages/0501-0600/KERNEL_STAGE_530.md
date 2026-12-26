# Этап 530 — SAFE-05: динамический выход syscall 17 через две PTE

**Дата:** 21.11.2026  
**Статус:** PASS в целевом QEMU/CPL3-профиле `surface`; SAFE-05 остаётся открытым.  
**Предэтапный Office Git backup:** `4c03a2c2ce9108d421295775cd9728e81cc41593` (`office/backup/stage-snapshots`).

## Проблема

После этапа 529 syscall 47 уже формировал системную статистику в динамическом выходном буфере через две PTE. Родственный syscall 17 (`p_resource_snapshot`) оставался привязан к фиксированной data-page: он требовал, чтобы все 20 qword назначения соответствовали одному физическому кадру, а сам собирал результат прямыми записями в страницу данных вызывающего. Это мешало использовать обычный динамический буфер и не давало одному компоненту размещать такой снимок в отдельном CPL3-объекте.

## Подход и архитектурные связи

Syscall 17 теперь проверяет границы пользовательского окна через `platform_component_user_range`, затем проверяет каждую из 20 PTE как User/RW/NX до изменения результата в памяти приложения. Исходные 160 байт копируются через общий CPL3 copy-in в kernel scratch, чтобы прочитать входной page cursor до перезаписи. Снимок собирается в scratch, после чего слова выдаются через `диспетчер_записать_слово_пользователю`. Это сохраняет проверяемый путь записи и отделяет сбор результата от пользовательской памяти.

Гостевой тест резервирует и отображает две страницы, помещает буфер на `reserve+4064` (32 байта в первой PTE, 128 — во второй) и заполняет все 20 слов уникальными sentinel-значениями; cursor заранее равен нулю. После syscall CPL3 копирует структуру в data-page, а host oracle сверяет версию 2, ID компонента, пять пар usage/limit, отсутствие sentinel и три нулевых резервных слова.

Механизм связан с syscall 17, полномочием чтения ресурсов, dynamic page map, PTE-правами, общим copy-in, kernel scratch и `p_reap`/ledger. Если убрать полную предварительную проверку, отказ на поздней PTE может оставить частичный снимок. Если не использовать scratch, сборка результата может изменить пользовательские данные до завершения проверки или повторно привязать ABI к фиксированной странице.

## Результат

Свежая сборка и QEMU 11.1/q35/TCG/128 МиБ/1 CPU прошли. syscall 17 вернул 160; все 20 слов обновлены, version=2, target ID=65537, quota pairs прошли проверку, reserved words равны нулю. Компонент завершён; освобождены 20 страниц, release ledger=20, faults и остаточные ресурсы=0.

**SHA-256 образа:** `c594fa685f2f8b616e041f8fba3c3841999131a1e0983c8befdee84544342069`.

## Проверка и границы

- `python -X utf8 -m py_compile tools/host/platform_check.py` — PASS.
- `python -X utf8 tools/host/build.py --out TEMP/stage530-syscall17-resource-cross-pte --platform-case surface` — PASS.
- `python -X utf8 tests/kernel/test_boot.py --build TEMP/stage530-syscall17-resource-cross-pte --timeout 180` — PASS; QEMU 11.1, q35/TCG, 128 МиБ, 1 CPU.
- Проверен один успешный dynamic copy-out. Отказные PTE-сценарии прежнего этапа 186 остаются отдельным доказательством. Этот этап не доказывает SMP, конкурентное изменение PTE, весь SAFE-05 или полную K8-регрессию.

## Файлы и строки

- `src/kernel/core/platform_runtime.gsl` — 4353 lines; syscall17 scratch build and checked copy-out.
- `src/drivers/platform_surface.gsl` — 489 lines; CPL3 mapped-two-PTE snapshot and sentinel oracle.
- `tools/host/platform_check.py` — 3779 lines; all-word and ledger checks.
- `docs/stages/KERNEL_STAGE_530.md` — 45 lines; stage report.
- `docs/reports/control-center/SAFE-05-SYSCALL17-OUTPUT-CROSS-PTE-530.md` — 9 lines; CRM report.
- `docs/roadmap/KERNEL_CHECKLIST.md` — 804 lines; current point and 513-stage register.
- `docs/roadmap/KERNEL_ROADMAP.md` — 1 lines; current point.
- `CHANGELOG.md` — 3406 lines; stage record.
- `TEMP/stage530-syscall17-resource-cross-pte/boot.log` — 143 lines; guest log.
- `TEMP/stage530-syscall17-resource-cross-pte/boot-report.json` — 705 lines; QEMU report.
- `TEMP/stage530-syscall17-resource-cross-pte/platform-report.json` — 289 lines; host acceptance report.
- `TEMP/stage530-syscall17-resource-cross-pte/build-report.json` — 202 lines; build report.
