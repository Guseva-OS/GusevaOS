# Этап 660 — DEV-04: ранний запрет PCI bus mastering

**Дата:** 24 ноября 2026 года  
**Предэтапный Office Git snapshot:** `691fe9c13a4a8333faef3afd3500489343673cdd`  
**Статус:** частичный результат; DEV-04 остаётся открытым.

## Цель и результат

Снизить риск DMA до появления IOMMU и безопасного DMA-аллокатора. При старте ядро сканирует PCI configuration space через механизм 1, очищает Bus Master Enable у найденных функций, перечитывает командный регистр и останавливает загрузку при ошибке проверки или если PCI-функции не обнаружены. Выдача CPL3 полномочий на I/O-порты CF8–CFF запрещена, чтобы компонент не мог повторно включить Bus Master через PCI configuration mechanism.

GSL-компилятор получил 32-битные операции ввода-вывода по порту, необходимые для записи адреса регистра в CF8. Политика диапазонов содержит проверки попадания, пересечения границы и разрешения соседних портов/MMIO.

## Проверки

- `python tools/host/build.py --out TEMP\stage660-pci-dma-lockdown --platform-case keyboard-identify-transport --platform-count 1` — сборка успешна.
- `python -m unittest tests.compiler.test_ports` — 4 теста PASS.
- `python -m unittest tests.kernel.test_platform` — 6 тестов PASS; в том числе отказ портовых полномочий, пересекающих CF8–CFF, и разрешение соседних портов/MMIO. Время около 115 секунд.
- `python tests/kernel/test_boot.py --build TEMP\stage660-pci-dma-lockdown --timeout 40` — PASS.
- `python tools/host/qemu_acceptance.py --build TEMP\stage660-pci-dma-lockdown --timeout 35` — PASS.
- QEMU 11.1.0, q35/TCG, UEFI, 128 МиБ, 1 CPU. PCI: найдено 5 функций, Bus Master снят у 5, readback errors=0. PS/2 Identify: supported=1, unknown=1, bad ACK rejected, silent device; CPL3-компонент завершён, возвращено 14 страниц, faults=0, живых ресурсов компонента нет.
- SHA-256 дискового образа: `2f994dde71404b774c6bc36fe9d932b41602e18ef5bc4c0835f90eab687e3152`.

## Границы результата

Это предварительная блокировка DMA, а не законченная изоляция DMA. IOMMU/VT-d/AMD-Vi, создание и отображение DMA-буферов, перевод физических адресов в адреса устройств, физическое оборудование и полная K8-регрессия не проверялись. DEV-04 остаётся частично реализованным; этап не закрывает критерий безопасного предоставления DMA устройствам.

Исправлена также host-приёмка: профиль `keyboard-identify-transport` добавлен к проверкам IDT vector 80 и APIC MMIO. Первый запуск qemu_acceptance выявил устаревшее ожидание IDT; после коррекции, новой сборки и повторного запуска приёмка прошла.

## Файлы и изменения

Инвентарь созданных/изменённых файлов, размеры ключевых артефактов и число строк приведены в инвентаре этапа (материал в рабочем архиве). Подробная запись для Control Center: DEV-04 — PCI bus mastering lockdown (материал в рабочем архиве).
