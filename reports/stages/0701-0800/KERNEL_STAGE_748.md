# Этап 748 — DEV-04: QEMU-приёмка GSL DMA page mapping

**Дата:** 27 ноября 2026 года  
**Результат:** PASS для ограниченного test-only профиля `vtd-dma-gsl-page`; DEV-04 остаётся частичным.

## Цель

Проверить в госте GSL-действие отображения DMA-страницы из этапа 691, включая права листьев, инвалидирование VT-d и очистку requester domain. Это prerequisite для дальнейшего UI-09, а не включение DMA для сетевой карты.

## Исправления

- Исправлена GSL-публикация таблиц второго уровня: root entry указывает на каталог, а directory entry — на leaf table. Ранее обе записи ссылались на текущий уровень, поэтому построенные GSL таблицы не соответствовали дереву VT-d.
- GSL QEMU-профиль теперь явно проверяет и печатает отображение EDU BAR как supervisor UC/NX перед DMA-сценарием. Host acceptance сохраняет обязательную проверку BAR-маркера и содержимого таблицы.
- Host acceptance сверяет leaf permissions по контракту профиля: GSL передаёт mapper значения `5` для read-only и `7` для read/write; legacy-профили сохраняют `1`/`3`. QMP snapshot проверяет именно опубликованные записи, а не только UART PASS.

## Проверки

- `GUSEVA_PLATFORM_DMA_DOMAINS_ONLY=1 python -m unittest tests.kernel.test_platform.PlatformTests.test_common_objects_and_devices` — **1/1 PASS**; harness выполнил GSL domain lifecycle и проверки map-page, включая RO/RW, конфликт, повторное отображение и неверные права.
- Target build: `python tools/host/build.py --iommu-test vtd-dma-gsl-page --platform-case 'рабочий-стол' --out TEMP/stage748-final6` — **PASS**, 9 компонентов; EFI 2 105 856 байт SHA-256 `264c00d5764f16346ca76cf034e02dae19bda071aaf46cfe824abb3295a4b2f3`; disk 17 825 792 байта SHA-256 `83bdcf87f2a4e190f062cda54547981bad07322cb9d79d2021d31fe0ff7f118d`.
- Target QEMU acceptance — **PASS**, QEMU q35/TCG, 128 MiB, 1 vCPU. EDU `00:04.0` выполнил разрешённую DMA, завершённые global IOTLB QI + WAIT, повторную разрешённую трансляцию и отказ записи в RO IOVA: reason 5/source `0x0020`; `GUSE` и `0xdeadbeef` сохранены. После проверки QMP подтвердил Bus Master off, TE off, context detach, active domains 0, quarantine 1/released 1, а registry и таблицы соответствуют ожидаемым снимкам.
- Обычная сборка рабочего стола: **PASS**, 9 компонентов; EFI 2 098 688 байт SHA-256 `fd502bc42fbf75f49bee4e13ebf137349d321fd375ba35716a27c7763d0d72ca`; disk 17 825 792 байта SHA-256 `7b46be2304ac3237d3a20e8f4dbc92d6bb63f45a1046143dcf43a4e6a7367159`.
- Обычный desktop QEMU acceptance — **PASS**: загрузка, передача UART-пакета, lifecycle supervisor/worker, READY мыши и доставка события ввода.
- Предэтапный Office Git snapshot: `8aeb143b2c1aa726485769cb2dd463f5b208fdf6`.

## Границы результата

Это QEMU/EDU доказательство ограниченного GSL map/activate/deny/invalidate/detach/release пути. Оно не закрывает DEV-04: общий production DMA-buffer/IOVA allocator, произвольные устройства и несколько requesters, таймауты VT-d/IOTLB, полную K8-регрессию и физическое оборудование не проверялись. NIC Bus Master, DMA, packet RX/TX и LAN не включались; UI-09 остаётся открытым.

## Артефакты

- Целевая сборка и QEMU: `TEMP/stage748-final6/build-report.json`, `boot.log`, `qemu-vtd-qi.trace`, `qemu-vtd-qi.events`, `iommu-discovery-intel-report.json`, `vtd-edu-*.bin`, `vtd-gsl-dma-registry-after-dma.bin`, `screen.png`.
- Обычная сборка и QEMU: `TEMP/stage748-normal-final/build-report.json`, `interactive-report.json`, `boot.log`, `screen.png`.
- Полный перечень 13 временных папок/1093 файлов этапа с размерами и числом строк для текстовых файлов: инвентарь артефактов (материал в рабочем архиве).
- Отчёт Control Center: DEV-04 — GSL DMA page mapping, Stage 748 (материал в рабочем архиве).
