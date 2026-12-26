# Этап 810 — DEV-04: detach только по квитанции QI в реестре домена

**Результат:** PASS для целевого GSL lifecycle: снятие VT-d context больше не принимает от вызывающего кода булево подтверждение. DEV-04 и карточка `DEV-04-660` остаются частичными/в работе.

## Резерв и причина

- Предэтапный Office snapshot: `bc61369ab8e3965ff0d10d1f07f3389aec9389ed`, ветка `office/backup/stage-snapshots`.
- В API `dma_домен_контекст_снять` оставался параметр `инвалидация_завершена: bool`. Хотя GSL verifier уже переводил запись домена в состояние 4 только после совпадения owner, IQH/IQT, completion token и чистого FSTS, каждый caller всё ещё передавал отдельный boolean. Убрал дублирующий флаг: detach теперь напрямую требует проверенное состояние из реестра.

## Изменения

- `dma_домен_контекст_снять` принимает только состояние реестра, размер, дескриптор и владельца; внутренний `dma_домен_владелец_проверить(...,4)` является единственным условием снятия context.
- Вызов в kernel self-check обновлён; все тестовые ABI-описания и вызовы синхронизированы. Неподтверждённый/чужой домен остаётся без изменения context, а успешная квитанция QI по-прежнему разрешает detach.
- Общее состояние сохраняет fail-closed порядок: карантин → проверка QI и запись квитанции → снятие context → освобождение таблиц/страниц.

## Проверки

- `python -m unittest tests.kernel.test_platform.PlatformTests.test_dma_domain_lifecycle -v` — PASS (1 тест): owner/generation, quarantine, pending/completed/timeout/IQE и QI-gated detach.
- `python tools/host/build.py --iommu-test vtd-dma-gsl-pmm-teardown --out work/stage810-qireceipt-detach` — PASS; GSL/kernel image собран заново.
- `python tools/host/qemu_acceptance.py --build work/stage810-qireceipt-detach --iommu-profile intel --timeout 90` — PASS, headless QEMU; `pmm_dma_teardown.result=PASS`, `gsl_dma_domain.result=PASS`, `KERNEL: ready`, журнал подтверждает release после verified QI/WAIT и detach.
- Образ `guseva-p0.img`: 17 825 792 байта, SHA-256 `76c40ad61c6ad7858a4c84b1c0cac1949cd7732c9009b3e01051b9f991b57c35`; `BOOTX64.EFI`: 2 187 264 байта, SHA-256 `d12985859c3dfe2042fc46c8236787698190d2be19f471f2218fd0f71e9f9f79`.

## Границы

Это целевое укрепление lifecycle-контракта в GSL и тестовом EDU/IOMMU сценарии. Оно не реализует production VT-d QI runtime и не доказывает физическую NIC/DMA, аппаратные ITE/timeout или полную K8-регрессию. DEV-04 не закрывается. Графический стенд не запускался; экранные кадры не открывались.

## Файлы и артефакты

- `src/kernel/core/platform_dma.gsl` — убран caller boolean, detach привязан к проверенному состоянию; относительно snapshot: +28/−30 строк.
- `src/kernel/core/kernel.gsl` — вызов новой сигнатуры в kernel self-check; относительно snapshot: +1/−1 строк.
- `tests/kernel/test_platform.py` — ABI и lifecycle-вызовы новой сигнатуры; относительно snapshot: +8/−9 строк.
- `docs/stages/KERNEL_STAGE_810.md` — этот отчёт, 35 строк; `docs/reports/control-center/DEV-04-QI-STATE-DETACH-810.md` — сводка карточки, 10 строк.
- `work/stage810-qireceipt-detach/stage810-artifact-inventory.md` — инвентарь 109 файлов сборки/приёмки, 115 строк; текстовые размеры и байтовые размеры перечислены там.
- Уточнение harness, выявленное аудитом на этапе 811: у нескольких ctypes вызовов detach был лишний аргумент сверх объявленного `argtypes`; ctypes его игнорировал. Это не влияло на core ABI и не отменяет зафиксированные отказы без receipt и разрешение detach с проверенным состоянием. В этапе 811 вызовы приведены к точной арности.
- Основные двоичные результаты: образ 17 825 792 байта; EFI 2 187 264 байта. Остальные результаты и их размеры/строки указаны в inventory.
- `docs/roadmap/KERNEL_CHECKLIST.md`, `docs/roadmap/KERNEL_ROADMAP.md`, `CHANGELOG.md` — текущая точка и границы DEV-04.
