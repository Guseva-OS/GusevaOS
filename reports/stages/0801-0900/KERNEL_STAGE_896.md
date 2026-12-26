# Этап 896 — DEV-05: отказ syscall 29 при активном DMA-domain

**Статус: PASS в заявленном объёме. DEV-05 остаётся частичным.**

## Результат

Сценарий сетевого CPL3-драйвера расширен проверкой отзыва собственного PCI device lease после активации связанного IOMMU DMA-domain. Драйвер выполняет syscall 29 до настройки/передачи TX и сохраняет результат. Приёмка сверяет источник-владельца, идентификатор lease и код syscall по гостевой трассе. Ожидаемый ответ `IPC_LIMIT`; сценарий завершается успешно только при совпадении.

После отказа драйвер продолжает обычную операцию: E1000 передаёт два кадра, QEMU backend захватывает их, затем драйвер останавливает requester, завершает QI WAIT и освобождает pin. Это подтверждает, что запрет удаления не только выдал правильный код, но и сохранил lease и активный путь устройства.

## Проверки

- `python -X utf8 tools/host/build.py --out TEMP/stage896-dma-revoke --platform-case network-pci-lease --iommu-test vtd-dma-edu-owner-pin-finalize` — PASS; EFI образ SHA-256 `4d585c8fb545395ffb93f016c30cba6ccafb809f651e36e13b9ac6ee99f6d998`.
- `python -X utf8 tools/host/qemu_acceptance.py --build TEMP/stage896-dma-revoke --iommu-profile intel` — PASS; QEMU 11.1.0, q35/TCG, Intel VT-d, 128 МиБ, 1 CPU.
- `boot-report.json`: активный владелец `65538`, PCI lease `66052`, syscall 29 result `IPC_LIMIT`; 2 TX descriptor завершены, оба Ethernet-кадра независимо захвачены QEMU, teardown и pin release PASS.
- `python -m unittest tests.kernel.test_platform.PlatformTests.test_dma_domain_lifecycle` — PASS.

Профиль без IOMMU также прошёл fail-closed, но он не считается проверкой активного DMA. Подтверждение этапа даёт отдельный Intel-IOMMU QEMU запуск.

## Границы

Это однопроцессорная проверка QEMU TCG, не физическая NIC-приёмка и не SMP/K8 регрессия. Отдельный сценарий снятия lease сетевого интерфейса ещё открыт. Поэтому DEV-05 не закрывается.

## Изменённые и созданные файлы

| Файл | Назначение | Строки |
|---|---|---:|
| `src/drivers/platform_network_mmio.gsl` | Гостевой вызов syscall 29 при активном DMA и проверка `IPC_LIMIT` | 271 |
| `src/kernel/core/platform_runtime.gsl` | Гостевая трасса syscall 29: владелец, lease, результат | 6,369 |
| `tools/host/qemu_acceptance.py` | Проверка трассы и результата активного DMA отзыва; запись факта в отчёт | 6,884 |
| `docs/roadmap/KERNEL_CHECKLIST.md` | DEV-05: этап 896 PASS, оставшиеся критерии | 1,070 |
| `docs/roadmap/KERNEL_ROADMAP.md` | Текущая точка — этап 896 | 320 |
| `CHANGELOG.md` | Запись результата этапа 896 | 5,890 |
| `docs/stages/KERNEL_STAGE_896.md` | Отчёт текущего этапа | 43 |
| `docs/reports/control-center/DEV-05-ACTIVE-DMA-REVOKE-896.md` | Карточка результата для Центра разработки | 5 |
| `TEMP/stage896-dma-revoke/boot-report.json` | Машинный отчёт Intel VT-d QEMU | 885 |
| `TEMP/stage896-dma-revoke/boot.log` | Гостевой последовательный журнал | 438 |
| `TEMP/stage896-dma-revoke/build-report.json` | Параметры и fingerprint сборки | 243 |
| `TEMP/stage896-dma-revoke/qemu-vtd-qi.trace` | Трасса VT-d/QI | 163 |
| `TEMP/stage896-dma-revoke/e1000-tx.pcap` | Два захваченных QEMU кадра | 252 байта |
| `TEMP/stage896-dma-revoke/guseva-p0.img` | Запускаемый EFI-диск образ | 17,825,792 байта |

Предэтапный резерв Office Git: `d8c4378c015c1e482e3ea2a70aa1267432609565`.
