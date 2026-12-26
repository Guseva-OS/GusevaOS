# Этап 826 — DEV-04: единая GSL-транзакция Device-TLB + WAIT

**Результат:** PASS в Native и headless Intel q35/TCG QEMU. Карточка `DEV-04-660` остаётся в работе: это тестовый runtime-путь, а не production DMA service.

## Резерв и цель

- Предэтапный Office Git snapshot: `bab21ac472f4dcd48064d0b3376776b24e56ed29`, ветка `office/backup/stage-snapshots`.
- Объединить для активного requester в одном GSL-действии preflight, Device-TLB + WAIT, публикацию IQT, ограниченное ожидание и fail-closed исход.
- Работа выполнена в каноническом каталоге `<локальная папка>`. Графический экран и Dev Shell не открывались.

## Изменение

- Добавлено `dma_qi_device_tlb_wait_выполнить`. Действие проверяет регистровую базу, активный дескриптор/владельца, GSTS (`TES` и `QIES`), FSTS, IQA, согласованные IQH/IQT, геометрию кольца, completion-буфер, token и лимит ожидания.
- После полного preflight оно строит Device-TLB invalidate + WAIT, очищает completion, публикует новый IQT через GSL, выполняет bounded WAIT и сверяет фактические IQH/IQT, token, FSTS и итоговые GSTS bits. Ошибка после публикации переводит домен в quarantine; до публикации отказ не меняет очередь.
- QEMU active-map mode 40 теперь выполняет TE transition, активирует GSL requester и вызывает единую транзакцию вместо раздельного assembly пути. Во время интеграции QEMU выявил потерянный TE transition: GSTS показывал QIES без TES. Transition и активация возвращены перед транзакцией; итоговый журнал подтверждает `TE=1`, `QIES=1`, успешный WAIT и чистые ITE/IQE.
- Fault-injection modes 44 (bounded timeout/quarantine) и 45 (synthetic ICE после публикации) сохранены на отдельном проверяемом пути и повторно прошли.

## Проверки

- `python -m unittest tests.kernel.test_platform.PlatformTests.test_dma_domain_lifecycle tests.kernel.test_platform.PlatformTests.test_common_objects_and_devices -v` — **PASS**, 2 теста. DMA ownership/activation, stale handles, QI timeout/fault/quarantine, multi-requester; common platform 1/3/7/32 компонентов и 1500 обменов.
- Чистая сборка `vtd-context-gsl-device-tlb-active-map` и Intel q35/TCG headless QEMU acceptance — **PASS**. В журнале: `GSL active Device-TLB + WAIT transaction completed`, PASS descriptor/WAIT, `QIES=1 TE=1`, ITE/IQE clear. GUP1 exit `7301`, outstanding IPC `0`, observer issues `[]`.
- `vtd-context-gsl-device-tlb-active-timeout` — сборка и Intel q35/TCG headless QEMU acceptance **PASS**. Ограниченное ожидание истекло; домен помещён в quarantine, context/mapping сохранены, teardown не выполнялся.
- `vtd-context-gsl-device-tlb-active-ice-postpub` — сборка и Intel q35/TCG headless QEMU acceptance **PASS**. Синтетический ICE после публикации вызвал quarantine; descriptor сохранён, serializer отказал без изменения output, teardown пропущен; реальный FSTS оставался чистым.
- `python -m py_compile src/kernel/arch/x86_64/platform_codegen.py` — **PASS**.

## Образы и доказательства

| Профиль | EFI bytes / SHA-256 | Диск bytes / SHA-256 | QEMU log |
|---|---|---|---|
| Active map, единая транзакция | 2 192 384 / `4ab39e9be5893a25412dac0734baf4c254bba93cb1038b8c65575642a072dc13` | 17 825 792 / `a0a6da345482ec111f69fd1b27fc177e71f13e254f9cbbb08f46257fc092bb4f` | `work/stage826-gsl-active-map/boot.log` |
| Timeout/quarantine, mode 44 | 2 193 408 / `a03717f2c7668e3c91d6e61027eeb473f2e3b5100af557b15ba9fc19c1b74a25` | 17 825 792 / `20720a6c33c8beb015bd31036baebb3288810ad3e5fdcecd725e9a493cb3579b` | `work/stage826-gsl-active-timeout/boot.log` |
| Synthetic ICE, mode 45 | 2 193 408 / `f1226d3080d3e5c72439c45f6a85b2f97f39c177c1fd16092adf6ee9b99d1b59` | 17 825 792 / `2d612af5fb35e5041a4906a988b4ca8fb97371998d2c338c87264e06c4e46558` | `work/stage826-gsl-active-ice-postpub/boot.log` |

Подробный перечень файлов, строк, размеров, SHA-256 и отчётов QEMU: инвентарь этапа (материал в рабочем архиве).

## Границы

Этап подтверждает единый сериализованный GSL test/bootstrap путь на UP QEMU. Он не включает production QI service, PCI Bus Master, реальный DMA/NIC, физическое оборудование, SMP или полную K8-регрессию. DEV-04 остаётся частичным.
