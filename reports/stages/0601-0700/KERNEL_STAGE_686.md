# Этап 686 — DEV-04: VT-d queued invalidation после GSL-публикации контекста

**Статус: PASS для целевого QEMU-профиля. DEV-04 остаётся частично реализованным.**

## Цель

Проверить, что GSL-построенный requester context сопровождается завершённой VT-d invalidation последовательностью: глобальная context-cache invalidation, глобальная IOTLB invalidation, затем WAIT с проверяемым completion token. Во время сценария translation и PCI Bus Master должны оставаться выключенными.

## Реализация

- Добавлен test-only профиль `vtd-context-gsl-qi` (режим 27). GSL регистрирует QEMU EDU `00:04.0` в DMA-домене и строит root/context entries общим builder-ом; QI очередь подготавливает архитектурный тестовый путь.
- Очередь содержит context-cache global (`0x11`), IOTLB global (`0x12`) и WAIT с token `0x51490001`. Ядро подтверждает продвижение IQH на 48 байт, completion token и отсутствие IQE, затем отключает QIES.
- QEMU trace подтверждает порядок `context-cache global → IOTLB global → WAIT completion`.
- Сценарий не включает TE, не разрешает Bus Master и не заявляет работающую DMA-трансляцию. Это подтверждение завершения invalidation в test-only пути, а не ещё интеграция completion с production detach/activate lifecycle DMA-домена.
- Исправлено условие GSL, чтобы режим 27 проходил ту же регистрацию requester/context, что и режим 26. Первая попытка обнаружила пропуск этой ветки и не засчитана; итоговая приёмка выполнена на пересобранном образе.

## Проверки

- Предэтапный Office Git snapshot: `ea58da24eaf10c1a98ac08c248349a8cd600c041` (`686 — связать DMA-домен с подтверждённой VT-d invalidation`).
- `python tools/host/build.py --iommu-test vtd-context-gsl-qi --out TEMP/stage686-vtd-context-gsl-qi` — PASS; EFI 4,722,688 байт, SHA-256 `18e2c8400efc9cce8c47fd898e715692b674f20bda699a18454bc34dfc02df76`.
- `python tools/host/qemu_acceptance.py --build TEMP/stage686-vtd-context-gsl-qi --iommu-profile intel --timeout 65` — PASS; QEMU version not recorded (old qemu=16 was VT-d VER=0x10), q35/TCG, 128 МиБ, 1 CPU.
- Интерактивная регрессия прошла: рабочий стол 1280×800, первый кадр видим, мышь READY и событие ввода доставлено.
- QEMU report: GSL context publication PASS; root `0x5c41000`, context `0x5c42000`, page-root `0x5c43000`; root entry `(0x5c42001, 0)`, requester `00:04.0` context entry `(0x5c43001, 0x101)`, DID=1/AW=1.
- QI report: completion PASS; IQH/T=48 байт, WAIT token `0x51490001`, QIES после сценария выключен, TE выключен. Trace содержит подтверждённый порядок трёх descriptor-ов. QEMU PCI readback: Bus Master выключен для 6/6 функций, ошибок 0.
- Полные машинные свидетельства и контрольные суммы перечислены в инвентаре артефактов (материал в рабочем архиве).

## Границы результата

Этап доказывает QEMU-выполнение конкретной очереди invalidation и WAIT completion для test-only профиля. Он не включает перевод домена в активное состояние, не разрешает устройству DMA, не реализует production IOVA/буферный allocator и не доказывает multi-requester recovery, аппаратный timeout/ITE, K8-регрессию или работу на физическом оборудовании. Следующий шаг DEV-04 — связать подтверждённую invalidation с безопасным снятием/повторной публикацией контекста в общем жизненном цикле домена, всё ещё при TE=0 и Bus Master off.

