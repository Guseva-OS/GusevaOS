# Этап 843 — DEV-04: QI receipt и lease-bound завершение DMA teardown

**Статус:** целевой native GSL lifecycle прошёл; DEV-04 остаётся открытым.

## Изменение

После снятия IOVA leaf домен остаётся в quarantine. Только успешная проверка matching QI WAIT создаёт receipt (status 4). Добавлены `dma_домен_контекст_снять_по_аренде` и `dma_домен_освободить_по_аренде`: обе операции заново разрешают домен через действующую generation-bound BAR lease, owner и зарегистрированный PCI BDF, требуют receipt, а освобождение дополнительно требует уже снятый context. Произвольный descriptor не может завершить teardown.

## Проверка

`python -X utf8 -m unittest tests.kernel.test_platform.PlatformTests.test_dma_domain_lifecycle` — **PASS**, 1/1 за 19.319 с. Проверено, что quarantine без QI receipt не позволяет снять context или освободить domain и не меняет VT-d таблицы; после receipt неверная lease и BDF также отвергаются без мутации, matching lease выполняет detach, затем release. Соседний requester сохраняет свой context и продолжает разрешаться.

GUI, Dev Shell и QEMU не запускались: это внутреннее изменение ядра и native GSL/fake-MMIO проверка. Результат не подтверждает production syscall/runtime path, физическую DMA или полную K8-регрессию.

## Границы

Lease-bound helpers пока не подключены к runtime dispatcher. Единый production lifecycle — остановка Bus Master, quarantine, снятие IOVA, QI WAIT, возврат PMM frame и очистка domain — ещё не собран в вызываемый путь. DEV-04 остаётся частичным и открытым.

Предэтапный Office snapshot: `ffe355748bd37e04f898af51ed987eff9aa30581`.

## Файлы

| Файл | Назначение | Строки; изменение относительно предэтапного snapshot |
|---|---|---:|
| `src/kernel/core/platform_dma.gsl` | receipt-gated context detach/domain release через BAR lease | 2734; +27 |
| `tests/kernel/test_platform.py` | pre-receipt, foreign lease/BDF refusal и успешный teardown lifecycle | 2388; +16 |
| `docs/stages/KERNEL_STAGE_843.md` | отчёт этапа | 31 |
| `docs/reports/control-center/DEV-04-DMA-QI-LEASE-RECEIPT-843.md` | история карточки DEV-04-660 | 10 |
| `CHANGELOG.md` | запись результата | обновлён |
| `docs/roadmap/KERNEL_ROADMAP.md` | текущая точка | обновлена |
| `docs/roadmap/KERNEL_CHECKLIST.md` | актуальный статус DEV-04 | обновлён |
