# Этап 529 — SAFE-05: выходной снимок syscall 47 через две PTE

**Дата:** 21.11.2026  
**Статус:** PASS в целевом QEMU/CPL3-профиле `surface`; SAFE-05 остаётся открытым.  
**Предэтапный Office Git backup:** `c16c81463d776d86041fa1f645f209e524de5b6a` (`office/backup/stage-snapshots`).

## Проблема и причина

До этого этапа syscall 47 принимал выходной 128-байтовый системный снимок только в фиксированной loader data-странице. Его диапазонный предфильтр `platform_user_range` заканчивался на границе одной PTE, хотя следующий шаг уже проверял каждое слово и права отображённой пользовательской страницы. Поэтому корректный динамический CPL3-буфер из двух страниц получал `IPC_BAD_POINTER` до проверки PTE.

## Решение и связи

Добавлен отдельный `platform_component_user_range` для пользовательского виртуального окна компонента `[0x800000000, 0x840000000)`, с обнаружением переполнения `address+bytes`. Он используется только syscall 47. Предфильтр сам не выдаёт права: перед первой записью ядро, как и раньше, проверяет каждую из 16 целевых qword-страниц через `диспетчер_кадр_пользовательского_буфера`, включая принадлежность компонента и PTE User/RW/NX. Затем все слова записываются через тот же проверяемый диспетчер.

Гостевой тест резервирует две страницы, отображает обе и помещает 128-байтовый выход на `reserve+4064`: 32 байта попадают в первую PTE, 96 — во вторую. Во все 16 слов заранее записаны разные sentinel-значения. После syscall тест копирует результат в CPL3 data-page для host oracle; тот сверяет версию, границы свободной/общей памяти, счётчики, нулевое поле и отсутствие каждого sentinel. Так проверяется не только возврат длины, но и реальная запись по всей границе.

Связанные механизмы: syscall 47 и полномочие `read_system_stats`, виртуальное окно пользователя, карты динамических страниц, права PTE, атомарная предварительная проверка диапазона и `p_reap`/resource ledger. Удаление общей проверки полного диапазона вернуло бы отказ корректному буферу; ослабление per-page проверки позволило бы частично записать снимок в чужую или read-only память.

## Результат

После расширения диапазона цельная QEMU/CPL3-приёмка прошла. syscall 47 вернул 128, все 16 слов заменены, версия=1, free=18938/total=18959, reserved word=0. QEMU 11.1/q35/TCG, 128 МиБ, 1 CPU; компонент завершён, освобождены 20 страниц, ledger=20, faults и остаточные ресурсы=0.

**SHA-256 образа:** `f2d4b1395a9f8aa914de1131c0eb42e21f03f07f95e9e20a009e11bffa9a25e5`.

## Проверка и границы

- `python -X utf8 -m py_compile tools/host/platform_check.py` — PASS.
- `python -X utf8 tools/host/build.py --out TEMP/stage529-syscall47-output-cross-pte --platform-case surface` — PASS.
- `python -X utf8 tests/kernel/test_boot.py --build TEMP/stage529-syscall47-output-cross-pte --timeout 180` — PASS.
- Проверен только успешный 128-байтовый выходной диапазон на одном CPU. Отказные PTE-пути остаются покрыты прежними этапами; новый профиль не доказывает SMP, гонки PTE, полный SAFE-05 или полную K8-регрессию.

## Файлы и строки

- `src/kernel/core/platform_runtime.gsl` — 4332 lines; ядровой диапазон и syscall 47 copy-out.
- `src/drivers/platform_surface.gsl` — 470 lines; CPL3-сценарий двух страниц и sentinel oracle.
- `tools/host/platform_check.py` — 3757 lines; проверка всех 16 слов и cleanup.
- `docs/stages/KERNEL_STAGE_529.md` — 45 lines; отчёт этапа.
- `docs/reports/control-center/SAFE-05-SYSCALL47-OUTPUT-CROSS-PTE-529.md` — 9 lines; запись карточки CRM.
- `docs/roadmap/KERNEL_CHECKLIST.md` — 803 lines; текущая точка и реестр 512 этапов.
- `docs/roadmap/KERNEL_ROADMAP.md` — 1 lines; краткая текущая точка.
- `CHANGELOG.md` — 3399 lines; запись этапа.
- `TEMP/stage529-syscall47-output-cross-pte/boot.log` — 142 lines; журнал гостя.
- `TEMP/stage529-syscall47-output-cross-pte/boot-report.json` — 686 lines; QEMU-отчёт.
- `TEMP/stage529-syscall47-output-cross-pte/platform-report.json` — 271 lines; машинная host-приёмка.
- `TEMP/stage529-syscall47-output-cross-pte/build-report.json` — 202 lines; отчёт сборки.
