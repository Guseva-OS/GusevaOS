# Этап 678 — DEV-04: VT-d queued invalidation для EDU

**Статус этапа: PASS в ограниченном профиле QEMU.** Карточка DEV-04 остаётся частично выполненной.

## Результат

Исправлен и проверен отдельный профиль `vtd-dma-edu-qi` (режим сборки 21). Ядро подготавливает 256-слотовую очередь VT-d, отправляет global IOTLB descriptor `0x12` и WAIT descriptor с записью completion token `0x51490001`, затем проверяет, что после invalidation доступна свежая разрешённая DMA-трансляция. Последующая запись EDU в read-only IOVA отклоняется: QEMU фиксирует VT-d fault reason 5 для source ID `0x0020`, а входные данные остаются неизменными.

## Исправленная ошибка

Первоначальная реализация читала GCMD и использовала прочитанное значение как основу для записи QIE. У Intel VT-d это командный регистр: чтение не даёт пригодного зеркала GSTS. QEMU trace показал, что такая запись выключала Translation Enable, поэтому проверка после QI не шла через ожидаемую активную трансляцию. Исправлено явной записью `TE | QIE` (`0x84000000`) и отдельным ограниченным ожиданием `GSTS.TES` и `GSTS.QIES`; после WAIT ядро также проверяет, что TES сохранился.

## Проверка

- Предэтапный Office Git snapshot: `7f6ab850082d50bc72edfd0610175eb6b6beab70`.
- Сборка: `python tools/host/build.py --out TEMP/stage678-vtd-qi --iommu-test vtd-dma-edu-qi --platform-case mouse-identify-transport` — успешна.
- Приёмка: `python tools/host/qemu_acceptance.py --build TEMP/stage678-vtd-qi --iommu-profile intel` — **PASS**, QEMU q35/TCG/UEFI, 128 MiB, 1 CPU.
- Trace содержит упорядоченно: `vtd_inv_desc_iotlb_global` → `vtd_inv_desc_wait_sw` → обновление свежей IOTLB-страницы для IOVA `0x7001000` → отказ записи в `0x7000000`, reason 5.
- Регрессия прежнего register-based профиля этапа 676 — QEMU acceptance **PASS**.
- EFI SHA-256: `bd24716331d6a48f7fda353223cd840c5e834d63d88244b633e0af2f7b2f39d6`; образ SHA-256: `96fd07e7e20afe1adbf57c42b75783bf29515343d90d8fbac60b5f9c9fb34ae1`.
- Артефакты и trace: `TEMP/stage678-vtd-qi/`.

## Границы результата

Это QEMU-only сценарий с тестовым EDU, а не production DMA allocator/domain API и не проверка физического VT-d. Этап не закрывает DEV-04 целиком: остаются интеграция управления DMA-буферами/доменами, дополнительные отказные сценарии, K8-регрессия и отдельная проверка на тестовом компьютере. SMP не является целью этого однопроцессорного профиля.
