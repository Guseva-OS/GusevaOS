# Этап 750 — DEV-04: безопасное снятие одной DMA IOVA

**Дата:** 27 ноября 2026 года  
**Результат:** PASS для одностраничного unmap в тестовом EDU-профиле; DEV-04 остаётся частичным.

## Цель

Снять ровно одну RW DMA-карту только после отключения Bus Master и карантина домена; до этого отказать без изменений. Shared second-level page root нельзя менять, пока другой зарегистрированный requester всё ещё на него ссылается.

## Изменение

Добавлено действие `dma_страницу_отвязать`. Оно требует домен в карантине, проверяет IOVA и ожидаемые права, находит leaf через сохранённый root, отказывает при другом живом descriptor с тем же page root и очищает только точный leaf. Повторное снятие отсутствующей записи безопасно отказывает. Действие не выполняет IOTLB invalidation самостоятельно: вызывающий сначала останавливает requester, затем очищает leaf, выполняет invalidation + WAIT и лишь после подтверждения продолжает отвязку и освобождение.

Тестовый путь Stage750 проверяет отказ до карантина без изменения таблиц, отключает EDU Bus Master, переводит домен в карантин, снимает только RW IOVA `0x07001000`, затем выполняет context/IOTLB invalidation + WAIT, отсоединяет контекст и освобождает домен. RO-сосед `0x07000000` сохраняется.

## Проверки

- Native `python -m unittest tests.kernel.test_platform.PlatformTests.test_common_objects_and_devices` — **PASS**, 1 тест; DMA harness дополнительно проверил отказ активного домена, отказ при ещё привязанном requester с общим page root, успешное снятие после detach соседнего контекста, сохранение RO leaf и отказ повторного unmap.
- Target build: `python tools/host/build.py --iommu-test vtd-dma-gsl-page --platform-case 'рабочий-стол' --out TEMP/stage750-final` — **PASS**, 9 компонентов; EFI 2 109 440 байт SHA-256 `b59916c70e150d1c76af6acbed2fec3a25768138aad97b0c68d5f2424e0313d1`; disk 17 825 792 байта SHA-256 `40b06209d2938890078484d502678296cb9b36b686a4be801b70cc50564da034`.
- QEMU q35/TCG, 128 MiB, 1 vCPU — **PASS**. Guest markers подтвердили безопасный отказ и unmap; QMP leaf snapshot содержит RO entry и нулевую RW entry; QI/WAIT и domain cleanup прошли. Desktop frame видим, UART-передача и доставка события мыши успешны.
- Реестр после сценария: active=0, quarantined=1, released=1. Bus Master выключен, VT-d translation после cleanup выключена.
- Предэтапный Office Git snapshot: `4fdc9b2334ca3e3ced801507fb9fa75712c89b40`.

## Границы

Это test-only EDU-приёмка ограниченной одностраничной операции. Она не создаёт production allocator для DMA буферов/IOVA и не разрешает использовать NIC DMA. Гостевой профиль содержит одного requester; общий page-root отказ для второго requester дополнительно проверен native harness. Физическая NIC, RX/TX, timeout/ITE, K8/SMP и полная регрессия ядра не проверялись. DEV-04 и UI-09 остаются открытыми.

## Артефакты

- QEMU: `TEMP/stage750-final/boot.log`, `interactive-report.json`, `iommu-discovery-intel-report.json`, QI trace/events, QMP page/registry captures и `screen.png`.
- Перечень 106 файлов сборки: инвентарь Stage750 (материал в рабочем архиве).
- Карточка Control Center: DEV-04 — безопасное снятие DMA IOVA, Stage 750 (материал в рабочем архиве).
