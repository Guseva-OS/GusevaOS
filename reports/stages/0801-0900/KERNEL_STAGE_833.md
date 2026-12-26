# Этап 833 — DEV-04: отказ переполненному адресу QI completion

**Результат:** PASS для гостевой проверки отказа и следующей штатной active Device-TLB + WAIT транзакции. Карточка `DEV-04-660` остаётся в работе.

## Резерв и изменение

- До изменения создан и отправлен предэтапный Office Git snapshot `06a0d4e4fa9d2b6c72bd8a0d8caeab94678b475f`; `office/backup/stage-snapshots` подтверждён тем же SHA.
- В Intel VT-d active-map профиле гость передал GSL action выровненный адрес completion `0xfffffffffffffff8`, для которого 8-байтовый диапазон переполняет адресное пространство.
- Перед вызовом установлены контрольные значения QI descriptor slots и completion; сохранены IQH/IQT, GSTS и FSTS. После ожидаемого отказа гость сверил их и только затем выполнил штатную транзакцию.
- Host acceptance требует новый маркер до маркера штатного WAIT; непрошедший отказ не может быть принят как успешный запуск.

## Проверки

- `python -m py_compile src/kernel/arch/x86_64/platform_codegen.py tools/host/qemu_acceptance.py` — PASS.
- `python tests/kernel/test_platform.py PlatformTests.test_dma_domain_lifecycle` — PASS; 14 invalid preflight случаев и lifecycle/multi-requester проверки завершились без мутаций при отказе.
- `python tools/host/build.py --out work/stage833-qicompletion-overflow/qemu-active-map --iommu-test vtd-context-gsl-device-tlb-active-map` — PASS; EFI SHA-256 `752b9b56af0fdb859a9f29d3cdca5d97a16c5f565fe3c6559a7b51c223a4209d`, образ SHA-256 `fea5c384de06f8a6e45436bc4a0abfe243d1835d18fe39bc1a4021b68c0f4ab2`.
- Intel q35/TCG headless QEMU acceptance — PASS, 128 МиБ. Гость выдал маркер отказа переполненного completion до доступа к адресу; затем штатная Device-TLB + WAIT транзакция завершилась.
- Общий запуск `tests/kernel/test_platform.py` был остановлен после нескольких `ERROR`, чтобы не держать машину под длительной нагрузкой. Он не считается прошедшим; полный traceback не получен. Это не заменяет адресный PASS выше.

## Границы результата

Проверен UP QEMU test/bootstrap путь на модели Intel VT-d. Этап не подтверждает физический VT-d/DMA, работу NIC, production QI сериализацию или полную K8-регрессию; DEV-04 не закрыт. Dev Shell и визуальная проверка не запускались.

## Артефакты

- Изменены: `src/kernel/arch/x86_64/platform_codegen.py`, `tools/host/qemu_acceptance.py`, `CHANGELOG.md`, `docs/roadmap/KERNEL_ROADMAP.md`, `docs/roadmap/KERNEL_CHECKLIST.md`.
- Созданы: этот отчёт и карточка Control Center (материал в рабочем архиве); логи, отчёты сборки и QEMU-артефакты находятся в `work/stage833-qicompletion-overflow/`.
- Точные размеры, строки и SHA-256 файлов этапа указаны в инвентаре (материал в рабочем архиве).
