# Этап 898 — DEV-05: гостевое снятие IPv4 interface и device lease

**Статус: PASS в QEMU-профилях. DEV-05 остаётся частичным до физической NIC-приёмки.**

## Результат

Сетевой драйвер проверяет syscall 29 в двух состояниях жизненного цикла:

- **Без DMA-domain (no-IOMMU):** syscall 29 удалил действующий IPv4 interface и PCI device lease (`0`). Повтор с тем же поколением вернул `IPC_STALE`; очиститель владельца подтвердил, что интерфейсная запись уже отсутствовала (`removed=0`).
- **После Intel VT-d DMA teardown:** syscall 95 выключил requester, завершил QI и снял pin, но quiesced domain остаётся закреплён за живым владельцем до `p_reap`. Попытка syscall 29 правильно вернула `IPC_LIMIT`. После завершения компонента reaper удалил domain, lease и одну IPv4 interface-запись (`removed=1`).

Intel-профиль при этом завершил E1000 TX: оба дескриптора завершены, QEMU захватил кадры; QI teardown и pin release прошли. Первый тестовый вариант ошибочно ожидал немедленный `0` после syscall 95; QEMU показал удержание quiesced domain до owner-reap. Критерий уточнён по фактическому lifecycle — код ядра не ослаблялся.

## Проверки

- `python -X utf8 tools/host/build.py --out TEMP/stage898-network-detach-r3 --platform-case network-pci-lease --iommu-test vtd-dma-edu-owner-pin-finalize` — PASS; image SHA-256 `eb4b24249df5e58a5c26147ec684200bb55f572115f27244f21a0ad1fec00760`.
- `python -X utf8 tools/host/qemu_acceptance.py --build TEMP/stage898-network-detach-r3 --iommu-profile none` — PASS; guest прямой detach `0`, stale повтор `IPC_STALE`, интерфейсный reaper removed `0`.
- `python -X utf8 tools/host/qemu_acceptance.py --build TEMP/stage898-network-detach-r3 --iommu-profile intel` — PASS; post-quiesce revoke `IPC_LIMIT`, E1000 TX 2/2 и независимый QEMU capture, owner reaper удалил 1 интерфейсную запись.
- Оба запуска: QEMU 11.1.0, q35/TCG, 128 МиБ, 1 CPU.

## Границы

Подтверждена программная гостевая логика в эмулируемых профилях. Это не физическая NIC/IOMMU-приёмка, SMP или полная K8-регрессия. DEV-05 не закрывается.

## Изменённые и созданные файлы

| Файл | Назначение | Строки |
|---|---|---:|
| `src/drivers/platform_network_mmio.gsl` | Проверка revoke/отложенного revoke/stale lease | 290 |
| `src/kernel/core/platform_runtime.gsl` | syscall 29 trace, cleanup trace и stale lease после преждевременного detach | 6,374 |
| `tools/host/qemu_acceptance.py` | Проверка syscall 29 и cleanup в Intel/no-IOMMU профилях | 6,906 |
| `docs/roadmap/KERNEL_CHECKLIST.md` | DEV-05 и записи этапов 896–898 | 1,073 |
| `docs/roadmap/KERNEL_ROADMAP.md` | Актуальная точка этап 898 | 320 |
| `CHANGELOG.md` | Запись результата этапа 898 | 5,902 |
| `docs/stages/KERNEL_STAGE_898.md` | Отчёт этапа | 50 |
| `docs/reports/control-center/DEV-05-NETWORK-INTERFACE-DETACH-898.md` | История результата для Control Center | 3 |
| `TEMP/stage898-network-detach-r3/boot-report-intel.json` | Машинный отчёт Intel VT-d профиля | 902 |
| `TEMP/stage898-network-detach-r3/platform-report-intel.json` | Сводка Intel VT-d acceptance | 168 |
| `TEMP/stage898-network-detach-r3/boot-intel.log` | UART Intel VT-d профиля | 447 |
| `TEMP/stage898-network-detach-r3/boot-report-no-iommu.json` | Машинный отчёт fail-closed/detach профиля | 670 |
| `TEMP/stage898-network-detach-r3/platform-report-no-iommu.json` | Сводка no-IOMMU acceptance | 108 |
| `TEMP/stage898-network-detach-r3/boot-no-iommu.log` | UART no-IOMMU профиля | 275 |
| `TEMP/stage898-network-detach-r3/e1000-tx.pcap` | Два захваченных кадра Intel-профиля | 252 байта |

## Сохранённые гостевые доказательства

- `TEMP/stage898-network-detach-r3/boot-report-intel.json`, `platform-report-intel.json`, `boot-intel.log`.
- `TEMP/stage898-network-detach-r3/boot-report-no-iommu.json`, `platform-report-no-iommu.json`, `boot-no-iommu.log`.
- `TEMP/stage898-network-detach-r3/e1000-tx.pcap` — пакетный захват Intel-профиля.
- Предэтапный Office Git snapshot: `fa9949869849d84a488d4c634f5a0bbebc7b5fd8`.
