# Этап 837 — DEV-04: GSL asynchronous QI submit

**Статус:** промежуточный результат этапа проверен; DEV-04 остаётся открытым.

## Результат

Добавлен `dma_qi_async_wait_submit`: GSL выполняет предварительную проверку coordinator, DMA-домена, VT-d регистров, QI ring, completion и границ/пересечений памяти; проверяет состояние QI и FSTS до мутации; формирует Device-TLB + WAIT, создаёт запись ожидания и публикует IQT. После публикации ошибка закрывается через quarantine, а запись остаётся закреплённой для последующего receipt. FSTS fault переводит активный requester в quarantine до записи в очередь.

Проверка намеренно уточнена по сравнению с этапом 836: одного tracker state недостаточно, поскольку submit должен владеть моментом публикации и сохранять token/ожидание. Однако это пока вызываемый GSL helper и native fake-MMIO путь, а не подключение к живому syscall/runtime.

## Проверка

- `python -X utf8 -m unittest tests.kernel.test_platform.PlatformTests.test_dma_domain_lifecycle` — **PASS**, 1/1, 19.153 с.
- Native no-entry DLL harness проверил отказ при alias coordinator/registry, штатную публикацию и единственное продвижение IQT, descriptor + WAIT, неверные owner/token, pending → completion и timeout → quarantine → verified receipt.
- Отдельно установлен FSTS.IQE перед submit: возврат quarantine, без изменений QI ring и IQT, coordinator остаётся пустым, requester становится недоступен.
- В этой задаче ядро, QEMU и GUI/Dev Shell не запускались. Проверка — host native unit harness с fake-MMIO.

## Границы

Реальный VT-d MMIO, production callsite, persistent coordinator/ring state в runtime, гостевая QEMU-приёмка свежей сборки, физический DMA/NIC и общая K8-регрессия не подтверждены. Этап не закрывает DEV-04. Следующий шаг — найти подходящее состояние и безопасный call path для runtime integration, затем отдельно выполнить guest acceptance. Не менять визуальную оболочку и не запускать демо в рамках внутреннего этапа.

## Файлы

| Файл | Назначение | Строки сейчас; изменение от snapshot |
|---|---|---:|
| `src/kernel/core/platform_dma.gsl` | bounded submit/publish для async QI WAIT | 2500; +93 |
| `tests/kernel/test_platform.py` | fake-MMIO submit, FSTS и lifecycle сценарии | 2296; +35 / −0 |
| `docs/stages/KERNEL_STAGE_837.md` | отчёт этапа | 34 |
| `docs/reports/control-center/DEV-04-QI-ASYNC-SUBMIT-837.md` | история карточки DEV-04-660 | 22 |
| `CHANGELOG.md` | запись результата и границ | обновлён |
| `docs/roadmap/KERNEL_ROADMAP.md` | актуальная точка | обновлена |
| `docs/roadmap/KERNEL_CHECKLIST.md` | незавершённый остаток DEV-04 | обновлён |

Предэтапный Office snapshot: `68996de0c39c8902bec25ff55b22a3a820314e97`.
