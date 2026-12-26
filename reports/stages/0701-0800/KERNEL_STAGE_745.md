# Этап 745 — UI-09: UC mapping первой страницы NIC BAR0

**Дата:** 27 ноября 2026 года  
**Статус:** PASS в узком QEMU-профиле; UI-09 остаётся в работе.

## Цель

До любого обращения драйвера к NIC подготовить атрибуты отображения первой физической страницы проверенного BAR0. Устройствовая область должна быть недоступна CPL3, неисполняема и отображаться uncached.

## Изменения

- Добавлен fail-closed разбор первого корректного UEFI memory descriptor BAR0: проверяются заголовок/границы реестра, BDF и BAR, тип и диапазон ресурса, выравнивание и физический адрес.
- До построения таблиц страниц ядро выделяет страницу BAR0 из обычной RAM-карты, проверяет конфликты с образом ядра, framebuffer, APIC/IOAPIC и VT-d и отображает её supervisor RW/NX с PWT+PCD (UC).
- Acceptance извлекает базу из гостевой трассы lease, требует совпадения страницы и сверяет права/cache bits по QMP CR3 snapshot.
- Отображается только первая страница BAR0; это не разрешение на доступ драйверу и не включение Bus Master.

## Проверки

- `python -m unittest tests.kernel.test_network_parser -v` — **78/78 PASS**.
- `python -m py_compile tools/host/build_impl.py tools/host/qemu_acceptance.py` — **PASS**.
- Сборка `python tools/host/build.py --platform-case network-pci-lease --out TEMP/stage745-network-bar-uc` — **PASS**, EFI 1 499 648 байт, SHA-256 `3602a2973ef063fc799af1dad7e06d924a114d60d591cc65bb0e6d41fafbe3e9`; disk 17 825 792 байта, SHA-256 `320de363883cba3038f7b0943b78779764eefb9287af312ded791face94bb978`.
- Целевой QEMU 11.1 q35/TCG, 128 MiB, 1 CPU — **PASS**. BAR lease base и первая mapped page равны `0x81040000`; CR3 snapshot подтвердил supervisor RW/NX, UC (PWT+PCD). Существующий lease smoke также сохранил binding 113, owner lease `66049`, отказ чужому компоненту и отказ stale handle.
- Обычный desktop QEMU acceptance на сборке без NIC-профиля — **PASS**, SHA-256 образа `d5dee426294494c0d890d5e6925fced1c85637851bb32d332dbb74f9d868d14f`.
- Предэтапный Office Git snapshot: `b51b0db1188fe2467dcf8f9226c3897ed290767f`.

## Границы результата

Не выполнялись чтение/запись NIC-регистров, PCI Bus Master, DMA, RX/TX, LAN, CPL3 NIC driver, физическая NIC, SMP или K8-регрессия. Этап подтверждает безопасные атрибуты отображения одной страницы и соответствие BAR lease, а не готовность сетевого устройства к работе.

## Артефакты

- QEMU: `TEMP/stage745-network-bar-uc/platform-report.json`, `boot-report.json`, `memory-report.json`.
- Обычный запуск: `TEMP/stage745-normal/qemu-acceptance.out`.
- Отчёт UI-09 (материал в рабочем архиве).
