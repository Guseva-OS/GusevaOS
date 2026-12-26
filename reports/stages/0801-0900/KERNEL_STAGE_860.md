# Этап 860 — DEV-04: активная EDU DMA под CPL3-владельцем

**Статус: ПРИНЯТ в ограниченном профиле Intel QEMU.** Проверен сквозной сценарий на одном CPU с QEMU EDU `00:04.0`. Это не закрывает DEV-04 целиком и не является проверкой физического оборудования.

## Что реализовано

- Добавлен профиль `vtd-dma-edu-owner-active` (`iommu_test_mode=49`) для изолированной проверки активной передачи DMA у настоящего CPL3-владельца, созданного штатным lifecycle.
- VT-d root table публикуется через GSL при выключенном TE; состояние RTADDR/RTPS проверяется до продолжения.
- Четыре PMM-страницы выделяются ниже 4 ГиБ. Владелец получает read-only source IOVA `0x07000000` и read/write target IOVA `0x07001000`.
- GSL активирует QI, выполняет global IOTLB invalidation + WAIT, проверяет наблюдаемую квитанцию, затем включает TE.
- EDU выполняет реальное чтение source и запись target; данные сверяются в физических кадрах.
- После передачи Bus Master очищен, двигатель EDU подтверждён как idle, TE отключён с сохранением QIES. Затем вызывается production `p_end → p_reap`; освобождение владельца/домена подтверждается только после QI WAIT. Все четыре PMM-страницы освобождаются после завершённого teardown.
- Host acceptance сохраняет проверки PCI lease и CPL3 MMIO, а также ожидает generation-reuse ID тестового владельца.

## Проверки и артефакты

- `python -m py_compile src/kernel/arch/x86_64/platform_codegen.py tools/host/build_impl.py tools/host/qemu_acceptance.py` — PASS.
- EFI build: `build_status=success`, профиль `vtd-dma-edu-owner-active`, размер EFI 1,598,976 байт; SHA-256 `935dec080819794e8bf096da59320c2cd74f978f3bd1c49e0cc4b3bbaa02c21f`.
- `python tools/host/qemu_acceptance.py --build TEMP/stage860-owner-active-build-r2 --iommu-profile intel --timeout 45` — PASS, QEMU 11.1.0, q35/TCG, 128 МиБ, 1 CPU, headless.
- Гостевой журнал подтвердил `DMA ACTIVE PASS`, разрешённую передачу, `TE=0` перед production reaper, завершённый owner QI teardown и освобождение четырёх страниц. Итоговая host-приёмка также сохранила PCI lease/MMIO проверки; `PLATFORM: faults=0`.
- EFI SHA-256: `935dec080819794e8bf096da59320c2cd74f978f3bd1c49e0cc4b3bbaa02c21f`; образ SHA-256: `9263427714a92141710643eb57b2b2479e0b991ac6889ee9bf9abe4d2ea33b8b`.
- Полные build/QEMU-артефакты: `TEMP/stage860-owner-active-build-r2` (материал в рабочем архиве), гостевой журнал: `boot.log` (материал в рабочем архиве), итог: `platform-report.json` (материал в рабочем архиве), VT-d discovery: `iommu-discovery-intel-report.json` (материал в рабочем архиве).

## Границы результата

- Подтверждена разрешённая DMA-передача в тестовом EDU QEMU под реальным CPL3 owner и teardown тем же production lifecycle.
- Запрещённая запись с ожидаемым VT-d fault не включена в этот активный owner-профиль; предыдущие тесты проверяли её отдельно. Она не объединена с текущей передачей в одном домене.
- Это не проверка физического NIC/IOMMU, сети, SMP или полной K8-регрессии. DEV-04 остаётся частичным.
- Графический стенд не запускался; изменялись только внутренние механизмы и headless QEMU acceptance.

Предэтапный Office snapshot: `e2d191dc5fba6f1bd04fa8a568ec027ca8700859`.
