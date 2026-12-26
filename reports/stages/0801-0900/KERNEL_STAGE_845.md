# Этап 845 — DEV-04: QI teardown после завершения владельца

**Статус:** сценарий native harness прошёл; DEV-04 остаётся открытым.

## Результат

Расширен multi-requester lifecycle test: после quarantine, снятия отображения и проверки QI WAIT fixture отзывает BAR lease и переводит component slot владельца в состояние exited, сохраняя kernel-owned DMA domain и его generation-bearing handle. Fixture затем моделирует прерывание supervisor cleanup сразу после context detach; повторный запуск receipt-gated cleanup освобождает оставшийся domain slot. Независимый requester 00:04.0 остаётся активен. Отказы до receipt, с чужим owner и stale generation по-прежнему сохраняют весь DMA registry.

## Проверка и границы

`python -X utf8 -m unittest tests.kernel.test_platform.PlatformTests.test_dma_domain_lifecycle` — **PASS**, 1/1 за 18.852 с. Это native GSL/fake-MMIO test: component exit смоделирован изменением lifecycle fixture, а не вызовом настоящего `component_reap`. GUI, Dev Shell и QEMU не запускались.

Этап подтверждает recovery после частичного detach, когда исходный owner уже exited и BAR lease отозвана, при наличии generation-bound domain и QI receipt. Он **не подключает** helper к настоящему reaper и не доказывает автоматическое освобождение при реальном отказе компонента. Runtime/reaper wiring, PMM frame release и K8 остаются открытыми; DEV-04 частичный.

Предэтапный Office snapshot: `32dfa536b6f1e5e311f77fb5c464e021e0179564`.

## Файлы

| Файл | Назначение | Строки; изменение относительно предэтапного snapshot |
|---|---|---:|
| `tests/kernel/test_platform.py` | завершённый owner и retry после частичного context detach | 2415; +3 |
| `docs/stages/KERNEL_STAGE_845.md` | отчёт этапа | 26 |
| `docs/reports/control-center/DEV-04-DMA-OWNER-EXIT-845.md` | история карточки DEV-04-660 | 10 |
| `CHANGELOG.md` | запись результата | обновлён |
| `docs/roadmap/KERNEL_ROADMAP.md` | текущая точка | обновлена |
| `docs/roadmap/KERNEL_CHECKLIST.md` | актуальный статус DEV-04 | обновлён |
