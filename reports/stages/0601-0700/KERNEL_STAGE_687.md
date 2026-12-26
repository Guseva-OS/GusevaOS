# Этап 687 — DEV-04: GSL-снятие VT-d контекста после QI completion

**Статус: PASS для целевого QEMU-профиля. DEV-04 остаётся частично реализованным.**

## Цель

Связать реально подтверждённое QEMU завершение VT-d queued invalidation с GSL-жизненным циклом DMA-домена: завершить invalidation, перевести домен через карантин, снять requester context и освободить домен. Без успешного WAIT ни один из этих переходов не вызывается.

## Реализация

- Добавлен test-only профиль `vtd-context-gsl-teardown` (режим 28), отдельный от этапов 685 и 686.
- QI-путь вызывает GSL-действия активации, карантина, снятия context entry и освобождения только после проверки IQH, WAIT token `0x51490001`, отсутствия IQE и подтверждения TE=0.
- До teardown тест сохраняет 16 байт исходной context entry. QMP после выполнения сравнивает этот снимок с ожидаемыми BDF `00:04.0`, DID=1, AW=1, затем подтверждает, что вся context table очищена.
- Исправлено размещение DMA registry: он начинается по `manager_state + 278528`, после 256-КиБ PMM-области и отдельного промежутка 16 КиБ. Размер области состояния увеличен до 294912 байт; kernel range guard совпадает с фактической границей. Это исключает наложение двух подсистемных областей.
- Новый профиль жёстко задан для EDU `00:04.0`, descriptor поколения 1 и владельца теста. Это не production API для произвольных устройств и не разрешение DMA.

## Проверки

- Предэтапный Office Git snapshot: `f62d3b72fc3e04148453e98d519c408497f50354` (`687 — связать VT-d invalidation с безопасным снятием DMA-контекста`).
- `python tests/kernel/test_platform.py PlatformTests.test_dma_domain_lifecycle` — PASS; включает отказ снятия контекста при `invalidation_completed=0` и успешные переходы quarantine → detach → release.
- `python tools/host/build.py --iommu-test vtd-context-gsl-teardown --out TEMP/stage687-vtd-context-gsl-teardown` — PASS; EFI 1 977 344 байта, SHA-256 `9e913d924c3375338910c6a377ed0824758e323e73297f1247a42dc751de908e`.
- `python tools/host/qemu_acceptance.py --build TEMP/stage687-vtd-context-gsl-teardown --iommu-profile intel --timeout 65` — PASS; QEMU version not recorded (old qemu=16 was VT-d VER=0x10), q35/TCG, 128 МиБ, 1 CPU; полный интерактивный desktop acceptance.
- QMP pre-detach snapshot: `(0x0000000005c43001, 0x0000000000000101)`; после вызова GSL detach все 4096 байт context table равны нулю, GSL подтвердил освобождение домена.
- QI trace: `context-cache global → IOTLB global → WAIT completion`; completion token совпал, IQH/T=48 байт, QIES выключен после теста. TE=0; Bus Master отключён для 6/6 PCI-функций, readback errors=0.
- Рабочий стол 1280×800, мышь READY, событие доставлено; UART guest execution завершился кодом 7301.
- Размеры, строки и SHA-256 всех исходников и 101 артефакта приведены в инвентаре (материал в рабочем архиве).

## Границы результата

Проверен test-only сквозной teardown, а не DMA-передача: TE и Bus Master оставались выключены на всём сценарии. Не проверены произвольные requester-ы, реальный DMA allocator/IOVA, timeout/ITE, multi-requester recovery, физическое устройство и K8-регрессия. Поэтому DEV-04 не закрыт и DMA-изоляция не объявляется готовой.

