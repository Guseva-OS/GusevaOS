# Этап 828 — DEV-04: запрет alias между QI-буферами и DMA-реестром

**Результат:** PASS в Native и Intel q35/TCG headless QEMU. Карточка `DEV-04-660` остаётся в работе.

## Резерв и найденный риск

- Предэтапный Office Git snapshot: `d9dd7e99bb852b901ca2860bc9c6713a839bcd2f`.
- GSL QI builder ранее исключал только пересечение completion-слова с QI-кольцом. Он не запрещал передать само DMA-состояние как кольцо или адрес completion. Запись дескриптора либо очистка completion могла тогда изменить учёт домена.

## Изменение

- `dma_qi_device_tlb_wait_пакет_построить` теперь проверяет арифметику конца диапазонов и отвергает пересечения QI-кольца или completion-слова с полным диапазоном DMA-реестра. Существующая проверка взаимного alias кольца и completion сохранена.
- Нативный multi-requester harness проверяет оба вида alias: кольцо внутри DMA-реестра и completion внутри DMA-реестра. Также проверяется переполняющийся диапазон реестра, который должен быть отклонён до разыменования. Для отказов сверяется полный 16-КиБ реестр и независимая страница QI-кольца.

## Проверки

- `python -m unittest tests.kernel.test_platform.PlatformTests.test_dma_domain_lifecycle -v` — **PASS**, включая новые alias-проверки и прежнюю матрицу 13 отказов.
- Свежая сборка `--iommu-test vtd-context-gsl-device-tlb-active-map` — **PASS**.
- `python tools/host/qemu_acceptance.py --build work/stage828-qi-buffer-alias-guard/qemu-active-map --iommu-profile intel` — **PASS**, Intel q35/TCG, 128 МиБ, 1 CPU. Гостевой журнал подтверждает `GSL active Device-TLB + WAIT transaction completed`, `TE=1`, `QIES=1`, ITE/IQE clear; acceptance report `result=PASS`, пакет завершился с кодом `7301`, IPC outstanding `0`, observer issues `[]`.
- EFI image: 2 192 384 bytes, SHA-256 `944e16644933e84523a1e16b759239ce4218f5d6d4d43da5aa91875deda71ca5`. Disk image: 17 825 792 bytes, SHA-256 `435d6a96f00a9eb10eaa5d33ab4124df3b2b41861da8d35fcb8d58a05401830c`.

## Границы

Подтверждён сериализованный UP test/bootstrap путь. Этап не подключает production QI service, не включает PCI Bus Master и не подтверждает физическую DMA/NIC, SMP или полную K8-регрессию. Графический экран и Dev Shell не запускались. DEV-04 остаётся частичным.

Полный перечень файлов и SHA-256: инвентарь этапа (материал в рабочем архиве).
