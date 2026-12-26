# Этап 914 — DEV-04: текущая E1000/VT-d приёмка и K8 после ATA PIO

**Дата:** 1 декабря 2026 года  
**Статус:** PASS для текущего Intel q35/TCG QEMU DMA-профиля и host K8 suites. DEV-04 остаётся частичным до физической приёмки.
**Предэтапный Office Git snapshot:** `28021761a0d666eccae099c43ce1c2112fab0f26` (`914 — DEV-04: current-tree post-ATA QEMU regression`).

## Цель

Повторно проверить E1000e + Intel VT-d на дереве после этапов 911–913 (включая CPL3 ATA PIO/syscall 99–100) и прогнать полную K8 host-регрессию.

## QEMU DMA-приёмка

Команды:

```powershell
python -X utf8 tools/host/build.py --iommu-test vtd-dma-e1000-rx-multi --platform-case network-pci-lease --out TEMP/stage914-dev04-current
python -X utf8 tools/host/qemu_acceptance.py --build TEMP/stage914-dev04-current --iommu-profile intel --timeout 120
```

- Сборка и QEMU acceptance: PASS, QEMU 11.1.0, q35/TCG, 128 MiB, 1 CPU; образ SHA-256 `746eb550331ff9c5f231a248c06f2d47d1d42540a80920cdbb7db71ec03f75c3`.
- Owner-bound E1000 TX: 2/2 descriptors завершены; QEMU независимо захватил два ожидаемых Ethernet кадра. Bus Master включался только на время передачи и был отключён после неё.
- E1000 RX: принято и доставлено отдельному CPL3 UDP listener три кадра через три RX descriptor; гостевой профиль завершился PASS.
- VT-d teardown: requester остановлен, QI WAIT завершён до снятия IOVA/pin; forged/stale handles отклонялись. Восемь PCI функций оставались с Bus Master disabled вне тестовой передачи; readback errors=0.
- Независимое подтверждение PMM/QMP: 18 401 страницы, 18 393 свободны, 8 live страниц; runtime map сверена со снимком QMP.

## Полная K8 host-регрессия

| Набор | Итог |
|---|---:|
| Compiler | 41/41 PASS |
| Integration | 26/26 PASS |
| Kernel | 166/166 PASS, 530.677 с |

Первый kernel прогон дал 165/166: тест PCI/UEFI NIC BAR освобождал fixture buffer до проверки сохранённого адреса. Исправлена только тестовая фикстура: сильные ссылки на NIC storage теперь сохраняются в положительном и отрицательных случаях. Целевой тест прошёл отдельно, затем полный kernel suite повторно прошёл 166/166. Исходная проверка ядра не ослаблялась.

## Граница результата

Это актуальная программная регрессия в QEMU TCG, не физическая NIC/IOMMU-приёмка и не доказательство аппаратных VT-d QI отказов или физического DMA teardown. SMP не проверялся и остаётся вне однопроцессорного контракта KERNEL 1.0. DEV-04 остаётся открытым до физической кампании.

## Артефакты

- `TEMP/stage914-dev04-current/boot-report.json`, `platform-report.json`, `interactive-report.json`, `e1000-tx.pcap`, `boot.log`, `e1000-qemu.log`.
- `TEMP/stage914-dev04-current/compiler-tests.log`, `integration-tests.log`, `kernel-tests.log` (первый прогон с найденным fixture-дефектом), `pci-uefi-test.log`, `kernel-tests-rerun.log`.
- Изменённый файл исходного теста: `tests/kernel/test_network_parser.py`.

