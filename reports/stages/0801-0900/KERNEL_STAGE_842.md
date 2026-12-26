# Этап 842 — DEV-04: IOVA teardown через аренду PCI BAR

**Статус:** целевой native GSL lifecycle прошёл; DEV-04 остаётся открытым.

## Изменение

Lease-to-domain resolver обобщён по разрешённому состоянию: status 1 используется для подготовки map, status 3 — для teardown после quarantine. Добавлен `dma_страницу_отвязать_по_аренде`: он получает generation-bound device lease, сверяет owner и kernel-recorded BAR identity/BDF, требует единственный quarantined DMA domain и только затем вызывает существующий page unmapper.

Активный domain не позволяет снять mapping. Quarantined domain позволяет снять его только при сохранённой соответствующей lease; owner mismatch, другой BDF и отозванная lease отклоняются до записи в таблицы. Освобождение кадра остаётся за вызывающим lifecycle после подтверждённого QI WAIT, как требует существующий контракт.

## Проверка

`python -X utf8 -m unittest tests.kernel.test_platform.PlatformTests.test_dma_domain_lifecycle` — **PASS**, 1/1 за 18.840 с. Проверены отказ unmap для активного домена, revoked lease, чужого owner и BDF mismatch с сохранением всех таблиц; корректная карантинная lease сняла leaf до QI WAIT, после чего существующие receipt, detach и release проверки прошли.

GUI, Dev Shell и QEMU не запускались. Это targeted native GSL/fake-MMIO сценарий, не production syscall и не физическое DMA.

## Границы

Lease-bound map/unmap helpers пока не вызываются runtime dispatcher; отсутствует единый production syscall, который связывает остановку Bus Master, quarantine, PTE teardown, QI WAIT receipt и возврат PMM frame. DEV-04 остаётся частичным и открытым.

Предэтапный snapshot для этапа 842 пропущен: использован снимок `6986136837c37e7f1e4cff8223e15e285b1e861a`, сделанный до этапа 841. После завершения этапа создан recovery snapshot `6789ee6860477b6b68d52b3a23a47cde0a4a0c0a`; он содержит результат 842, но не заменяет пропущенную точку до изменений.

## Файлы

| Файл | Назначение | Строки; изменение относительно этапа 841 |
|---|---|---:|
| `src/kernel/core/platform_dma.gsl` | status-aware lease resolver и lease-bound unmap | 2641; +14 |
| `tests/kernel/test_platform.py` | отказные teardown и успешное снятие после quarantine | 2355; +21 |
| `docs/stages/KERNEL_STAGE_842.md` | отчёт этапа | 21 |
| `docs/reports/control-center/DEV-04-DMA-LEASE-UNMAP-842.md` | история карточки DEV-04-660 | 7 |
| `CHANGELOG.md` | результат этапа | обновлён |
| `docs/roadmap/KERNEL_ROADMAP.md` | текущая точка | обновлена |
| `docs/roadmap/KERNEL_CHECKLIST.md` | актуальное состояние DEV-04 | обновлён |



