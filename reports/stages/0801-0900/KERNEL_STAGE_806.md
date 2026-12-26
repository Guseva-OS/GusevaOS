# Этап 806 — DEV-04: подтверждённый QI WAIT перед teardown DMA

**Результат:** PASS для GSL-подтверждения QI и teardown в профиле QEMU EDU. Карточка `DEV-04-660` остаётся в работе; DEV-04 не закрыт.

## Резерв и цель

- Предэтапный snapshot: `0f8fa0dc9f026aa3d6d0ff25fa5f2d571b0ab478` (`office/backup/stage-snapshots`).
- Цель: не разрешать удаление DMA-контекста и освобождение его физических страниц по одному host/caller boolean. GSL должен проверить фактический результат QI WAIT и только затем выдать домену teardown-состояние.

## Реализация

- В DMA-реестре различаются активный домен, карантин без подтверждения QI и карантин с проверенным завершением QI. При ошибке WAIT домен остаётся в карантине; backing PMM frames удерживаются.
- `dma_qi_завершение_проверить` проверяет владельца, IQH/IQT, ожидаемый и фактический token и FSTS. Для quarantined-домена только согласованное завершение без IQE/ITE переводит его в состояние, допускающее detach/release.
- Отвязка context, освобождение domain и удаление таблиц страниц закрыты для caller boolean без GSL receipt. Карантинный requester может сформировать только descriptor для необходимой инвалидации.
- QEMU test profile записывает в GSL-реестр результат настоящего VT-d QI WAIT перед detach. Исправлены вызов активации DMA-домена и область стека для 12-аргументного GSL action; прежняя область повреждала стек после прохождения DMA-сценария.
- Синтетический receipt в тесте пула PT остаётся синтетическим и отдельно обозначен в коде; он не является аппаратным результатом.

## Проверки

- `python -m py_compile src/kernel/arch/x86_64/platform_codegen.py tests/kernel/test_platform.py` — PASS.
- `python -m unittest tests.kernel.test_platform.PlatformTests.test_dma_domain_lifecycle -v` — PASS: caller boolean и IQE не дают разрешения teardown; подтверждённый token после карантина разрешает cleanup.
- Свежая сборка `python tools/host/build.py --iommu-test vtd-dma-gsl-pmm-teardown --out work/stage806-qiu-receipt-final` — PASS.
- `python tools/host/qemu_acceptance.py --build work/stage806-qiu-receipt-final --iommu-profile intel --timeout 90` — PASS, headless QEMU 11.1.0, q35/TCG, 128 MiB, 1 CPU. EDU DMA isolation, GSL domain lifecycle и PMM teardown завершились успешно; QI completion token `0x51490002` подтверждён. Финальное состояние: context detached после verified invalidation, active domains `0`, quarantined `1`, released `1`, Bus Master и DMA translation выключены.
- Образ: 17 825 792 байта; SHA-256 `1f2676af59df3beb7ed2ec6339e34f28ae30ecc2498c6d2119c747a33b4caa86`. EFI SHA-256 `3240077ec310c12943117c881a5800b092a11212692ac000b4f0113718729d20`.

## Границы результата

Проверен виртуальный EDU/IOMMU путь в QEMU. Это не подтверждает физическую NIC, работу на реальном VT-d, аппаратные ITE/timeout, production QI service или полную K8-регрессию. Этап не закрывает DEV-04. Графический стенд не запускался и кадры не оценивались.

## Файлы и артефакты

- `src/kernel/core/platform_dma.gsl` — статусы домена и запрет teardown до QI receipt; относительно предэтапного snapshot: +33/−19 строк.
- `src/kernel/core/kernel.gsl` — синтетический receipt в отдельном тесте пула PT; +5/−0.
- `src/kernel/arch/x86_64/platform_codegen.py` — guest receipt, активация домена и исправление stack frame; +49/−1.
- `tests/kernel/test_platform.py` — lifecycle assertions и ABI stub; +20/−3.
- `docs/roadmap/KERNEL_CHECKLIST.md`, `docs/roadmap/KERNEL_ROADMAP.md`, `CHANGELOG.md` — статус и история этапа.
- Артефакты сборки, QEMU и отчёты: `work/stage806-qiu-receipt-final/`; общий QEMU acceptance log: `work/stage806-final-qemu.log`.
- Созданы отчёт этапа `docs/stages/KERNEL_STAGE_806.md` (38 строк) и карточка `docs/reports/control-center/DEV-04-QI-RECEIPT-806.md` (10 строк).
