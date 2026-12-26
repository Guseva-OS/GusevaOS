# Этап 1024 — DEV-04: current-tree Intel VT-d/E1000 и DMA lifecycle

**Результат: ограниченный PASS в UP/QEMU и нативном harness. DEV-04 остаётся открытым до физической приёмки NIC/IOMMU и аппаратных отказов VT-d QI.**

## Что проверено

- Сборка канонического дерева: `python -X utf8 tools/host/build.py --platform-case network-pci-lease --iommu-test vtd-dma-reaper-no-base --out TEMP/stage1024-dev04-current` — PASS.
- QEMU: `python -X utf8 tools/host/qemu_acceptance.py --build TEMP/stage1024-dev04-current --iommu-profile intel --timeout 90` — PASS, QEMU 11.1.0, q35/TCG, один CPU, 128 MiB; итоговый halt подтверждён. SHA-256 образа: `d9539608bd39cf066d08bf22b657eb909ff234e02a33fe057bf966a7b5cd25a5`.
- В гостевом E1000e-профиле подтверждены TX 2/2, приём одного Ethernet-кадра 60 байт, CPL3 PCI/MMIO lease, DMA unmap и QI WAIT до снятия pin. Это программная модель QEMU, не физическая карта.
- Нативная адресная проверка: `python -X utf8 -m unittest tests.kernel.test_platform.PlatformTests.test_dma_domain_lifecycle -v` — PASS, 1 тест за 45,708 с. Внутри проверены два независимых BDF/domain/root, изоляция при quarantine, отказ чужого владельца/BDF и отозванной аренды, сохранность соседнего домена и завершение teardown только после QI receipt.

## Найденное несоответствие

Падавший native сценарий имел ошибочные смещения в фикстуре: второй PCI resource записывался в область device-lease таблицы, а второй lease и его отзыв — вне таблицы. Исправлены адреса фикстуры: каталог ресурсов использует базу `38016` и шаг `40`, device lease таблица — базу `34304` и шаг слота `64` (слот 1 начинается с `34368`). После поправки тот же целевой тест прошёл. Код ядра из-за этого сбоя не менялся.

## Границы

Это не полная K8-регрессия. Последняя полная кампания — этап 997: compiler 41/41, kernel 166/166, integration 26/26; после неё K8 не повторялась. QEMU не подтверждает реальную NIC, IOMMU firmware/аппаратные VT-d QI ошибки, DMA на физическом устройстве или SMP. Отдельный физический тестовый ПК пока недоступен. Поэтому этап подтверждает только текущий software/QEMU-профиль и целевой native DMA lifecycle, не закрывая DEV-04.

## Изменения и доказательства

- `tests/kernel/test_platform.py` — исправлены 9 значений адресов в multi-requester fixture; число строк не изменилось. Функциональный код ядра не изменялся в рамках этого этапа.
- `TEMP/stage1024-dev04-current/` — сборка и отчёты гостевой приёмки, включая `platform-report.json`, `qemu-vtd-qi.trace`, `qemu-vtd-qi.events` и `e1000-tx.pcap`.
- Предэтапный Office Git snapshot: `8541fdac56862a6d90a65c13a3744505a3e32cfc`.
