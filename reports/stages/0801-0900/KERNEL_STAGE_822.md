# Этап 822 — DEV-04: проверка аппаратной базы QI ring по активному IQA

**Результат:** PASS в Native и двух headless Intel q35/TCG QEMU-профилях. DEV-04 и карточка `DEV-04-660` остаются частичными.

## Резерв и цель

- Предэтапный Office Git snapshot: `0c94a14aa58fe5705dfa9cf4a22a69d1264d4150`, ветка `office/backup/stage-snapshots`.
- До построения дескрипторов сверять переданный GSL адрес кольца с фактически настроенной аппаратной базой IQA. Несовпадение должно завершаться до любой записи в кольцо и completion.
- Работа выполнена в канонической папке `<локальная папка>`. Dev Shell и экранные кадры не открывались.

## Реализация

- Global QI GSL transaction читает IQA low/high dword и требует `IQA.low == queue`, `IQA.high == 0` перед чтением/изменением содержимого кольца. Проверка действует вместе с аргументами, QIES=1, TE=0 и чистым FSTS/GSTS guard.
- QEMU guest probe передаёт иной допустимый page-aligned адрес, заранее ставит разные sentinel-значения в кольцо и completion и требует отказ `3`. После возврата он сверяет оба sentinel, сбрасывает их и выполняет обычную QI transaction.
- Host acceptance требует PASS marker отказа IQA mismatch и штатного завершения единой транзакции.

## Проверки

- `python -m py_compile src/kernel/arch/x86_64/platform_codegen.py tools/host/qemu_acceptance.py tests/kernel/test_platform.py` — **PASS**.
- `python -m unittest tests.kernel.test_platform.PlatformTests.test_dma_domain_lifecycle -v` — **1/1 PASS**.
- Свежий Intel q35/TCG headless QEMU `vtd-context-gsl-device-tlb-active-map` — **PASS**. Гость отверг несовпадающий IQA до мутации, оба sentinel сохранились; затем реальный QI completion и Device-TLB/ATS сценарий прошли. EFI 2 189 824 байта, SHA-256 `735b8e1cd48f56de5105985827e350fba6d9ca1ce54904037e98c213637d766c`; образ SHA-256 `6a2746a881e91f3368aabe75cc3173466cc8cf7df6da729dc024bc2f05cbbe80`.
- Отдельный `vtd-context-gsl-device-tlb-active-iqe-postpub` — **PASS**. Единая транзакция завершилась; последующий фактический QEMU IQE сохранил результат `PASS_QEMU_IQE_FAIL_CLOSED`, context/mapping сохранены, teardown не выполнялся.

## Границы

Проверка выполнена в Intel VT-d эмуляции QEMU 11.1.0 q35/TCG, 128 MiB, один CPU. Она не доказывает физическое устройство или DMA/NIC, SMP-конкурентность, произвольную IRQ recovery или полную K8-регрессию. Global QI остаётся синхронным сериализованным bootstrap/test path; DEV-04 целиком не закрыт.

## Файлы этапа

Код, roadmap/чек-лист, отчёты и бинарные свидетельства с размерами и SHA-256 собраны в инвентаре (материал в рабочем архиве).
