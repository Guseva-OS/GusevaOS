# Этап 881 — DEV-04: проверка BDF по идентичности PCI-аренды

**Дата:** 30 ноября 2026 года  
**Результат:** PASS в свежем headless Intel q35/TCG QEMU; DEV-04 остаётся в работе.

## Предэтапный Office snapshot

`d53eb477a2971290d4b82ecb580d6b0330983e53`, ветка `backup/stage-snapshots`, отправлен до исходных правок этапа 881.

## Что изменено

- При syscall 95 ядро снимает ожидаемый requester BDF из живой kernel-owned PCI-аренды до остановки requester и переносит его через unmap в QI recovery.
- Recovery теперь требует совпадения BDF DMA-записи с ожидаемым BDF, полученным независимо из аренды. Несовпадение отклоняется до записи QI-пакета, изменения completion или очистки IQE.
- Guest fault-профиль подменяет BDF на другое значение в допустимом диапазоне, проверяет отказ и сохранность runtime, IQE/FSTS, IQH/IQT, descriptor/WAIT и completion; затем восстанавливает fixture и выполняет retry с исходным requester.
- Host acceptance требует оба новых гостевых маркера, поэтому неполная проверка не засчитывается как PASS.

## Проверки

- Сборка: `python -X utf8 tools/host/build.py --out TEMP/stage881-valid-bdf/build --platform-case network-pci-lease --iommu-test vtd-dma-edu-owner-pin-finalize-qi-iqe` — SUCCESS.
- `python -X utf8 -m py_compile tools/host/qemu_acceptance.py` — PASS.
- `python -X utf8 tools/host/qemu_acceptance.py --build TEMP/stage881-valid-bdf/build --timeout 90 --ram 128 --iommu-profile intel` — PASS, Intel q35, TCG, 128 MiB, 1 CPU.
- Гостевой тест: `valid foreign BDF recovery refused=1`; сохранение runtime/IQE/ring/completion подтверждено; затем корректный requester прошёл recovery и WAIT, IQE очищен, pin/domain освобождены.
- QEMU filter-dump независимо сохранил один ожидаемый Ethernet-кадр длиной 60 байт (`GUSEVA865-PRODUCTION-DMA-TX`).
- `git diff --check` — PASS; выводит только уже существующие предупреждения преобразования LF/CRLF в рабочем дереве.

EFI: 1 705 984 байта, SHA-256 `723a2ac5ba7067ae8c6fda81f8b9ed93193dade5fb28dc3e4bb0cc53d443a56f`.  
Образ: 17 825 792 байта, SHA-256 `07edff9ff6018d7b31a32f9bd379258b7b0b723dfa1851795bae66e4d87333dd`.

## Границы

Проверен адресный UP-сценарий QEMU и lease-bound teardown на Intel VT-d эмуляции. Полная K8 после серии тестовых изменений, SMP, физическая NIC/IOMMU и безопасность против конкурентной модификации PTE этим этапом не подтверждены. DEV-04 остаётся открытым.

## Файлы

| Путь | Назначение | Изменение / размер |
|---|---|---:|
| `src/kernel/core/platform_dma.gsl` | Сверка ожидаемого BDF и гостевой отказной сценарий | +63 / −15 строк; 4 698 строк |
| `src/kernel/core/platform_runtime.gsl` | Получение BDF до остановки и передача в recovery | +7 / −3 строки; 6 166 строк |
| `src/kernel/core/platform_acceptance.gsl` | Прокидывание fixture BDF в acceptance helper | +5 / −4 строки; 2 739 строк |
| `tools/host/qemu_acceptance.py` | Обязательная проверка двух маркеров BDF-отказа | +2 / −0 строк; 6 705 строк |
| `docs/stages/KERNEL_STAGE_881.md` | Этот отчёт | 53 строки |
| `docs/reports/control-center/DEV-04-QI-FOREIGN-BDF-881.md` | Краткая история этапа в Control Center | 9 строк |
| `CHANGELOG.md` | История этапа | +6 / −0 строк; 5 805 строк всего |
| `docs/roadmap/KERNEL_CHECKLIST.md` | Чек-лист этапов DEV-04 | +1 / −0 строк; 1 059 строк всего |
| `docs/roadmap/KERNEL_ROADMAP.md` | Текущая точка и предыдущий этап | +3 / −1 строка; 297 строк всего |
| `TEMP/stage881-valid-bdf/build/BOOTX64.EFI` | Свежая EFI-сборка | 1 705 984 байта |
| `TEMP/stage881-valid-bdf/build/guseva-p0.img` | Свежий диск-образ QEMU | 17 825 792 байта |
| `TEMP/stage881-valid-bdf/build/platform-report.json` | Host-приёмка профиля PCI lease | 179 строк; SHA-256 `28981baa67653bdd20d0291282ded403b44e12a413864eb87036d6982311462b` |
| `TEMP/stage881-valid-bdf/build/iommu-discovery-intel-boot.log` | UART гостевого запуска | 498 строк; SHA-256 `e0e9af2e1e9a493c31c70b192d037495cd80038c9eeb4e1a4ce09fc0794d351d` |
| `TEMP/stage881-valid-bdf/build/e1000-tx.pcap` | Независимый захват отправленного кадра | 100 байт; SHA-256 `c3a0a90b273514a34486829206bd7e87294a920996a65a83e62925530aebe8e5` |
| `TEMP/stage881-valid-bdf/build/build-report.json` | Fingerprint свежей сборки | 243 строки; 29 744 байта |
| `work/stage881-qemu-r7.log` | Результат QEMU acceptance | 964 строки; 55 150 байт; `result=PASS` |
| `work/stage881-office-prebackup.log` | Подтверждение Office snapshot | 5 строк; 469 байт; snapshot `d53eb477a2971290d4b82ecb580d6b0330983e53` |
