# Этап 691 — DEV-04: отображение DMA-страницы из GSL

**Статус:** сборка PASS; гостевая QEMU-приёмка ожидается. Этап не принят, DEV-04 остаётся частично реализованным.

## Цель

Добавить в GSL ограниченное отображение физических страниц в DMA IOVA для зарегистрированного VT-d домена. Новый путь должен проверить владельца и состояние домена, границы и выравнивание таблиц, адреса ниже 4 ГиБ, разрешённые права и отсутствие конфликтов до первой записи в page tables.

## Реализация

- Добавлено действие `dma_страницу_отобразить` в `src/kernel/core/platform_dma.gsl`.
- Действие принимает только права `5` (read-only) и `7` (read/write), требует выровненные страницы и адреса ниже 4 ГиБ.
- До изменения таблиц проверяются сохранённый page-root, ожидаемые root/context entries, пустая leaf entry, повторное отображение и перекрытие физической страницы с registry/table/metadata областями.
- После отказа записи в RO IOVA test-only QEMU-профиль отключает EDU Bus Master, помещает домен в quarantine, выполняет context-cache и IOTLB invalidation с WAIT, проверяет `IQH=IQT=80`, `TE=1`, `QIES=1`, `IQE=0`, затем снимает context entry и освобождает запись.
- Для тестовой конфигурации добавлен профиль сборки `vtd-dma-gsl-page`; сценарий остаётся изолированным от штатного запуска.

## Проверенное

- Сборка `python tools/host/build.py --iommu-test vtd-dma-gsl-page --platform-case 'рабочий-стол' --out TEMP/stage691-vtd-dma-gsl-page` завершилась успешно.
- `build-report.json`: `build_status=success`, `platform_count=9`, `iommu_test=vtd-dma-gsl-page`, `boot_test=not run by build.py`.
- EFI: 1 985 024 байта, SHA-256 `1f899c0a919f85e961a509316fad777cadae9196f124865971edac172d4fd8b7`.
- Runbook для выделенного тестового компьютера: TEST_ON_TEST_PC.md (материал в рабочем архиве).
- Снимок исходников перед фиксацией гостевой приёмки отправлен в Office Git: `7b5ca8d72248f5b5f2fe0306ff12e49c99c811d7` (`691 — VT-d GSL DMA page mapping до гостевой приёмки`). Runbook использует именно этот commit, выполняет свежую сборку и затем гостевую QEMU-приёмку.

## Что ещё требуется для PASS

На выделенном тестовом компьютере выполнить команду из runbook и проверить полный exit code, interactive report, IOMMU reports, QEMU trace и QMP snapshots. До появления этих результатов нельзя утверждать, что DMA mapping и очистка работают в гостевой системе. Текущая сборка сама по себе не доказывает работу DMA-изоляции.

## Границы

Этап проверяет один test-only EDU requester в QEMU. Production DMA buffer/IOVA allocator, произвольные устройства и requesters, timeout/ITE recovery, K8 и физическое оборудование остаются открытыми.
