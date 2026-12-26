# Этап 491 — SAFE-04: устаревший IRQ release после повторной выдачи

**Дата:** 21 ноября 2026 года  
**Статус:** целевой этап принят Codex; SAFE-04 остаётся в работе.

## Результат

Расширен гостевой CPL3-сценарий отзыва IRQ lease (этап 490). После освобождения старого lease компонент получает новый handle того же ресурса и взводит его. Затем повторный `release` со старым handle обязан вернуть `IPC_STALE`; после этого release нового handle обязан вернуть 0.

Компонент печатает `S491PASS` только при обоих ожидаемых результатах. Host-приёмка требует этот гостевой маркер, затем проверяет итоговый снимок состояния: старое событие не ACK-нуто, а capabilities, IPC-запросы, device leases и object references очищены. Так проверяется не только код возврата старого handle, но и то, что он не снял новый lease.

## Проверка

- Предэтапный Office Git backup отправлен в `office/backup/stage-snapshots`: `3ad723ef956b9938ab5eb00e89279c1edc384d65`, метка `491 — устаревший IRQ release после повторной выдачи`.
- Сборка: `python -X utf8 tools/host/build.py --out TEMP/stage491-stale-irq-release --platform-case ожидание-многих` — PASS.
- QEMU: `python -X utf8 tests/kernel/test_boot.py --build TEMP/stage491-stale-irq-release --timeout 60` — PASS; QEMU 11.1/q35/TCG/128 МиБ/1 CPU, UEFI.
- В `boot.log` присутствует `S491PASS`; 2 компонента, 41 страница возвращена, faults=0.
- IRQ events/ACK — 1/0; живых capabilities, IPC-запросов, device leases и object references — 0.
- SHA-256 EFI: `38b1106fbcdd9c497d5ed1a0d486d33fb9f40d1230225491fb920e4364044584`; образ: `106dc46ba97f13fa23eb76b30381491f8f32539c6c2f6cae3e9a56ca4ba87b23`.
- Артефакты: `TEMP/stage491-stale-irq-release/`; `platform-report.json` — 114 строк, `boot.log` — 152 строки, EFI — 1 304 064 байта, диск — 17 825 792 байта.

## Границы

Один адресный профиль, один CPU. Полный SAFE-04, K8, SMP и физическое оборудование не проверялись. ABI и ядро не менялись; расширен только гостевой приёмочный сценарий и его host-проверка.

## Файлы и объём

Созданы: этот отчёт этапа — 28 строк; `docs/reports/control-center/SAFE-04-IRQ-STALE-RELEASE-491.md` — 22 строки. Относительно предэтапного backup изменены: `src/drivers/platform_device.gsl` (+15 строк), `tools/host/platform_check.py` (+4/−1), `CHANGELOG.md` (+5), `docs/roadmap/KERNEL_ROADMAP.md` (+1/−1) и `docs/roadmap/KERNEL_CHECKLIST.md` (+1/−1).
