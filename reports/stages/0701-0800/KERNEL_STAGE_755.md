# Этап 755 — DEV-04: гостевой тест PMM-выделения ниже DMA-лимита

**Дата:** 27 ноября 2026 года  
**Результат:** PASS для ограниченного GSL PMM-пути в QEMU и QMP-проверки; DEV-04 остаётся частичным.

## Что сделано

В профиле `--memory-test` добавлен вызов `pmm_allocate_below(manager_state, 64 МиБ)` после инициализации менеджера физических страниц. Гость проверяет отказ для лимитов ниже 1 МиБ, не выровненного лимита и границы выше 4 ГиБ без изменения счётчиков; успешный кадр должен быть выровнен и находиться строго ниже 64 МиБ. Затем проверяются нулевое содержимое, освобождение, повторная выдача того же кадра уже обнулённым и отказ двойного освобождения с восстановлением accounting.

Добавлен `tools/host/pmm_dma_guest_acceptance.py`: он запускает именно этот memory-test образ в QEMU, ждёт упорядоченные гостевые маркеры, снимает кадр и структуру PMM через QMP `pmemsave`, сравнивает их с инвариантами и сохраняет JSON-отчёт.

## Проверки

- Native `python -m unittest tests.kernel.test_platform.PlatformTests.test_pmm_dma_address_limit`: **PASS, 1/1**.
- Свежая EFI-сборка `python tools/host/build.py --memory-test --out TEMP/stage755-memory-dma`: **PASS**. EFI — 1 512 448 байт, SHA-256 `81b159ce384ed0b0e8de48fda7dc14ba304d54101c7f798616d9b44e506adae3`; образ — 17 825 792 байта, SHA-256 `ccb4460aca5724fac2ad58b9ca68fd4f29f8dd462523d49495bce38807a618bd`.
- Targeted QEMU/QMP `python tools/host/pmm_dma_guest_acceptance.py --build TEMP/stage755-memory-dma --timeout 45 --ram 128`: **PASS** на QEMU 11.1, q35/TCG, 128 МиБ, UP/1 vCPU. Кадр `0x10e000` ниже эксклюзивной границы `0x4000000`; QMP подтвердил нулевое содержимое после повторной выдачи и согласованный accounting PMM (`total=18893`, `free=18891`, `live=2`). Между UART-снимком и QMP-снимком один дополнительный кадр оказался занят: `free=-1`, `live=+1`; инвариант суммы и предел изменения соблюдены.
- Широкий `python tests/kernel/test_boot.py --build TEMP/stage755-memory-dma --timeout 45 --ram 128` **не прошёл целиком**: память и ядро дошли до `KERNEL: ready`, затем существующий CPL3 smoke завершился сообщением `PROCESS: syscall checks failed`. Поэтому широкая регрессия не считается PASS и не приписывается DMA-проверке.

## Границы результата

Проверено только безопасное выделение PMM-кадра с физическим адресом ниже заданного лимита, гостевой lifecycle этого кадра и обнуление при повторном использовании. Профиль не активирует IOMMU requester или DMA устройства. Это не production DMA-buffer/IOVA allocation, не привязка к владельцу/домену, не pin/unmap lifecycle и не NIC DMA/RX/TX. K8, SMP и физическое оборудование не проверены. DEV-04 и UI-09 остаются открытыми.

**Предэтапный Office snapshot:** `6161e2735268da8860e6b3fa9638c3840258e57a` (`office/backup/stage-snapshots`).

## Артефакты

- QEMU/QMP отчёт: `TEMP/stage755-memory-dma/pmm-dma-guest-report.json`.
- Гостевой UART: `TEMP/stage755-memory-dma/pmm-dma-guest-boot.log`.
- Снимки QMP: `pmm-dma-guest-frame.bin`, `pmm-dma-guest-state.bin` в том же каталоге.
- Полный инвентарь файлов и строк: Stage 755 inventory (материал в рабочем архиве).
- Карточка Control Center: DEV-04 — guest PMM DMA-limit allocation (материал в рабочем архиве).
