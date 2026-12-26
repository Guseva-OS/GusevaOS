# Этап 836 — DEV-04: bounded asynchronous QI wait tracking

**Статус:** промежуточный результат принят в рамках DEV-04; сам пункт открыт.

## Результат

Добавлен GSL coordinator для отслеживания одного опубликованного Device-TLB + WAIT запроса без spin-wait. Он хранит 96-байтовую запись владельца, generation-bearing DMA handle, токена, ожидаемых IQH/IQT и completion, а также лимита опросов.

- `dma_qi_async_wait_begin` принимает только пустую запись, активный домен и корректные непересекающиеся диапазоны для coordinator, registry, VT-d MMIO, QI ring и completion.
- `dma_qi_async_wait_poll` обрабатывает один предоставленный runtime-снимок регистров за вызов. Неверный владелец/токен не изменяет запись; исчерпание лимита передаётся существующему checker и приводит к quarantine.
- Таймаутный слот остаётся занятым. Он освобождается только после успешного WAIT либо проверенной receipt после quarantine.
- Публикация IQT и сохранение записи в production runtime в этом этапе не интегрированы. Caller обязан сериализовать публикацию и затем вызвать coordinator. DEV-04 остаётся частичным.

## Проверка

- GSL kernel object собран compiler bootstrap для `x86_64-pc-windows-msvc`; ядро и QEMU не запускались.
- `python -X utf8 -m unittest tests.kernel.test_platform.PlatformTests.test_dma_domain_lifecycle` — **PASS**, 1/1, 18.924 с. Native no-entry DLL harness проверил отказ чужого владельца и stale token без мутации, pending → completed, запрет ack до receipt после timeout/quarantine и освобождение после receipt.
- Стенд/GUI не открывался: этап меняет только внутренний QI wait coordinator.

## Границы

Это GSL coordinator primitive и его native проверки, а не production runtime integration, реальное MMIO polling, QEMU-проверка, физическая DMA/NIC или полная K8-регрессия. Следующий шаг DEV-04 — подключить один сериализованный runtime caller с постоянным состоянием и подтвердить гостевой сценарий. SMP остаётся вне контракта KERNEL 1.0.

## Файлы

| Файл | Назначение | Строки / изменение от snapshot |
|---|---|---:|
| `src/kernel/core/platform_dma.gsl` | begin/poll/ack для одного QI WAIT | 2467; +130 / −0 |
| `tests/kernel/test_platform.py` | native сценарии владельца, pending, timeout и receipt | 2278; +32 / −0 |
| `docs/stages/KERNEL_STAGE_836.md` | этот отчёт этапа | 36 |
| `docs/reports/control-center/DEV-04-QI-ASYNC-WAIT-836.md` | история карточки DEV-04-660 | 32 |
| `CHANGELOG.md` | запись фактической проверки | обновлён |
| `docs/roadmap/KERNEL_ROADMAP.md` | текущая точка | обновлена |
| `docs/roadmap/KERNEL_CHECKLIST.md` | незакрытый остаток DEV-04 и история этапа | обновлён |

Предэтапный Office snapshot: `3c862fbd2998be7fd2e15e23f9cda0aa75eac030`. Он создан до изменений этапа 836.
