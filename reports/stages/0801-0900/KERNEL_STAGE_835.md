# Этап 835 — DEV-04: запрет публикации QI-пары после quarantine

**Результат:** подтверждён fail-closed контракт: общий Device-TLB + WAIT builder отказывает карантинному DMA-домену до изменения очереди и реестра. DEV-04 остаётся в работе.

## Основание

После отказа QI домен сохраняет контекст и mappings в quarantine. Низкоуровневый helper разрешает отдельно построить Device-TLB descriptor для диагностики, но общий builder требует активный домен. Это ограничение необходимо: действующий production runtime ещё не предоставляет проверяемое подтверждение, что PCI Bus Master остановлен, поэтому новый QI-запрос для teardown публиковать нельзя.

## Изменение и проверка

- Уточнён комментарий `dma_qi_device_tlb_wait_пакет_построить`: карантинный descriptor не означает разрешение публикации.
- В native multi-requester сценарий добавлена проверка отказа QI-пары после quarantine; сравниваются все 4096 байт кольца и весь DMA-реестр до и после отказа.
- `python tests/kernel/test_platform.py PlatformTests.test_dma_domain_lifecycle` — PASS, 1/1 за 19.217 секунды.
- GUI, Dev Shell, сборка системного образа и QEMU не запускались: исполняемая логика ядра не менялась, изменились только комментарий и native harness.

## Границы

Это подтверждение fail-closed поведения тестового GSL builder, не production DMA runtime и не физическая проверка Bus Master. Реальная сериализация production QI, NIC/DMA на оборудовании и полная K8-регрессия остаются открытыми. Этап не закрывает DEV-04.

## Файлы этапа

| Файл | Назначение | Изменение |
|---|---|---:|
| `src/kernel/core/platform_dma.gsl` | Поясняет запрет generic QI publication для quarantine | +3 / −1 строка |
| `tests/kernel/test_platform.py` | Проверяет отказ без мутации ring и registry | +3 / −0 строк |
| `docs/stages/KERNEL_STAGE_835.md` | Номерной отчёт ядра | 32 строки |
| `docs/reports/control-center/DEV-04-QI-QUARANTINE-PUBLISH-835.md` | Отчёт карточки | 33 строки |
| `CHANGELOG.md` | Запись о проверенном результате | +5 / −0 строк |
| `docs/roadmap/KERNEL_ROADMAP.md` | Актуальная точка разработки | +1 / −0 строк |
| `docs/roadmap/KERNEL_CHECKLIST.md` | Этап 835 без преждевременного закрытия DEV-04 | +1 / −0 строк |

Созданы 2 Markdown-отчёта, всего 65 строк. Предэтапный Office snapshot `9227c1ec19ff4d02fc8eb0dfa37b6df7918676e3` отправлен в `office/backup/stage-snapshots`.
