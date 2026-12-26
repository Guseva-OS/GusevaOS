# Этап 688 — DEV-04: сохранить GSL DMA-контекст при отказе QI

**Статус: PASS для отказного QEMU-профиля. DEV-04 остаётся частично реализованным.**

## Цель

Проверить границу между VT-d queued invalidation и GSL-жизненным циклом DMA-домена: если очередь выдаёт IQE до WAIT completion, ядро не должно активировать, помещать в карантин, отвязывать или освобождать requester context.

## Реализация

- Добавлен test-only профиль `vtd-context-gsl-iqe` (режим 29). Он публикует GSL root/context entries для EDU `00:04.0`, обрабатывает context-cache global descriptor, затем намеренно подаёт неверный IOTLB descriptor с reserved granularity. WAIT расположен следом, но аппаратная очередь до него не доходит.
- IQE-ветка проверяет IQH=16, IQT=48, нулевой WAIT token, `GSTS.TE=0`, `GSTS.QIES=1` и `FSTS.IQE=1`. Она не вызывает GSL activate/quarantine/detach/release и не выключает QIES, который нельзя безопасно переиспользовать после sticky IQE.
- QEMU/QMP приёмка сохраняет очередь, completion word, context table и 128 байт GSL DMA-реестра. Проверяются исходная context entry, зарезервированный descriptor, владелец/BDF, неизменные счётчики active/quarantine/release и отсутствие выполнения WAIT в QEMU trace.
- Исправлен тестовый UEFI ABI: режим 29 передаёт ядру адреса root/context/page-root таблиц, необходимые GSL context builder. Без этих аргументов профиль корректно останавливался до публикации контекста; после исправления повторная сборка и QEMU-приёмка прошли.

## Проверки

- Предэтапный Office Git snapshot: `bcceb5cfdfb8dd92c01de4aab5f3878201271812` (`688 — отказ QI не меняет GSL DMA-контекст`), родитель `f62d3b72fc3e04148453e98d519c408497f50354`.
- `python -m py_compile tools/host/build_impl.py tools/host/qemu_acceptance.py src/kernel/arch/x86_64/platform_codegen.py` — PASS.
- `python tools/host/build.py --iommu-test vtd-context-gsl-iqe --out TEMP/stage688-vtd-context-gsl-iqe` — PASS; EFI 1 977 344 байта, SHA-256 `a3fa798099edf7fd5841404a800b1a655e6f992250135fd192df98a4262cd5b4`.
- `python tools/host/qemu_acceptance.py --build TEMP/stage688-vtd-context-gsl-iqe --iommu-profile intel --timeout 65` — PASS на QEMU version not recorded (old qemu=16 was VT-d VER=0x10), q35/TCG, 128 МиБ, 1 CPU; экран 1280×800, мышь READY и событие доставлено, UART-передача/исполнение завершились кодом 7301.
- Гостевой снимок: `GSTS=0x44000000`, `IQH=16`, `IQT=48`, `FSTS=0x10`; completion word равен 0. QEMU trace показывает context-cache descriptor → продвижение головы очереди → IQE на следующем IOTLB descriptor; WAIT trace отсутствует.
- GSL header после IQE: `signature=1196772180`, `version=1`, `slots=255`, `active=0`, `next_domain=2`, `created=1`, `quarantined=0`, `released=0`. Слот 1 остаётся `(generation=1, domain=1, owner=1196772180, requester=32, status=1, context, root, page-root|AW=1)`.
- QMP context entry осталась `(page-root|1, 0x101)`, page-root пуста. Счётчики PCI Bus Master и TE остаются закрытыми; DMA-трансляция не включалась.
- Инвентарь исходников и всех артефактов сборки/QEMU с размерами, строками и SHA-256: инвентарь этапа (материал в рабочем архиве).

## Границы результата

Это синтетический отказной профиль одного EDU requester в QEMU. Он подтверждает сохранение GSL reservation/context при IQE до WAIT, но не доказывает production recovery или безопасное последующее обслуживание sticky IQE. Реальная DMA-трансляция и Bus Master не включались. Не проверены timeout/ITE, несколько requester-ов, DMA buffer/IOVA allocator, физическое оборудование, K8-регрессия и общий DEV-04 lifecycle.
