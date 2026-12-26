# Этап 492 — SAFE-04: устаревший IRQ arm после повторной выдачи

**Дата:** 21 ноября 2026 года  
**Статус:** целевой этап принят Codex; SAFE-04 остаётся в работе.

## Результат

После отзыва IRQ lease компонент получает новый handle того же слота и взводит его. Затем он вызывает `arm` со старым handle; ожидаемый ответ — `IPC_STALE`. Контрольный повторный `arm` нового handle должен также вернуть `IPC_STALE`, поскольку новый lease остаётся взведённым. После этого новый handle успешно освобождается.

Гость выдаёт маркер `S492PASS` только если обе проверки `arm` вернули `IPC_STALE`, старое поколение отказало, и новый lease очистился. Host-приёмка требует этот маркер и фиксирует `irq_stale_arm_after_regrant=true` в отчёте. Это доказывает, что старый handle не меняет состояние нового lease.

## Проверка

- Предэтапный Office Git backup отправлен в `office/backup/stage-snapshots`: `8df3047a80b54b0e40cd48a9c60982a19e0b1892`, метка `492 — отказ старому IRQ handle при взведении нового поколения`.
- Сборка: `python -X utf8 tools/host/build.py --out TEMP/stage492-stale-irq-arm --platform-case ожидание-многих` — PASS.
- QEMU: `python -X utf8 tests/kernel/test_boot.py --build TEMP/stage492-stale-irq-arm --timeout 60` — PASS; QEMU 11.1/q35/TCG/128 МиБ/1 CPU, UEFI.
- В `boot.log` есть `S492PASS`; 2 компонента, 41 возвращённая страница, faults=0.
- IRQ events/ACK — 1/0; capabilities, IPC-запросы, device leases и object references — 0.
- EFI SHA-256 `cf513e5dd8901947286a1ac2f92735e07967c883491598a114e55cb0eea17e91`; образ SHA-256 `ff78c0b09bd8cc42f7bda0edb6324fca753b214c847f8cb493e29b76e1ae4498`.
- Артефакты: `TEMP/stage492-stale-irq-arm/`; `platform-report.json` — 115 строк, `boot.log` — 153 строки, EFI — 1 304 576 байт, диск — 17 825 792 байта.

## Границы

Один адресный профиль, один CPU. Полный SAFE-04, K8, SMP и физическое оборудование не проверялись. ABI не расширялся; изменены гостевой приёмочный сценарий и его host-проверка.

## Файлы и объём

Созданы: этот отчёт этапа — 28 строк; `docs/reports/control-center/SAFE-04-IRQ-STALE-ARM-492.md` — 21 строка. Относительно предэтапного backup изменены `src/drivers/platform_device.gsl` (+16 строк) и `tools/host/platform_check.py` (+2/−1 строки).
