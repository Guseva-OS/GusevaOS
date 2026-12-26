# Этап 922 — DEV-04: E1000/Intel VT-d и K8 после интеграции BLK-01

**Статус:** PASS для повторной программной приёмки QEMU и текущих host K8-наборов. DEV-04 остаётся частичным до физической кампании.

## Цель и результат

Повторно проверить изменённый общий CPL3 IPC/device runtime после этапа 921, особенно затронутый драйвер, на E1000/Intel VT-d, затем выполнить compiler, kernel и integration suites.

- E1000e TX: два CPL3-дескриптора завершились, QEMU capture подтвердил два ожидаемых Ethernet-кадра по 60 байт; Bus Master включался только на TX и выключен после него. Ring остановлен и очищен.
- E1000 RX: три 60-байтовых UDP-кадра через три RX-дескриптора достигли CPL3 listener. Intel VT-d unmap/QI WAIT и pin release завершились в правильном порядке; forged/stale generation handles отказаны.
- Все восемь PCI функций остались с Bus Master disabled после сценария; readback errors=0. Runtime PMM bitmap сверён с QMP/UEFI: 18 399 страниц всего, 18 391 свободна, 8 живых; allocation failures=0.
- K8 host suites на том же дереве: compiler 41/41 PASS, kernel 166/166 PASS за 543,761 с, integration 26/26 PASS. QEMU boot acceptance PASS, q35/TCG, 128 MiB, 1 CPU; guest CPU halted.

## Проверка и артефакты

Предэтапный Office Git snapshot: `71c69ab31fee0c6558113b588634779749141d36`.

```powershell
python -X utf8 tools/host/build.py --iommu-test vtd-dma-e1000-rx-multi --platform-case network-pci-lease --out TEMP/stage922-dev04-current
python -X utf8 tools/host/qemu_acceptance.py --build TEMP/stage922-dev04-current --iommu-profile intel --timeout 120
python -X utf8 -m unittest discover -s tests/compiler -v
python -X utf8 -m unittest discover -s tests/kernel -v
python -X utf8 -m unittest discover -s tests/integration -v
```

Образ SHA-256 `95bc482bca1e62d3956eecc7c31ee54875ff19faf300e1b2114974d503375d90`; QEMU 11.1.0, single-CPU TCG. Артефакты: `TEMP/stage922-dev04-current/` — 71 файл, 42 987 387 байт; `BOOTX64.EFI` 1 752 064 байта, `guseva-p0.img` 17 825 792 байта, `boot-report.json` 52 070 байт, `boot.log` 22 544 байта, `e1000-tx.pcap` 404 байта, логи K8-наборов. Эти файлы — сборка и доказательства, не физическая приёмка.

## Границы

QEMU TCG и host suites не доказывают работу физической NIC/IOMMU, реальные аппаратные VT-d QI отказы, физический DMA teardown или SMP. Никаких изменений исходного кода на этом этапе не понадобилось. DEV-04 остаётся открытым до физической кампании; KERNEL 1.0 остаётся однопроцессорным контрактом.

## Файлы этапа

- Созданы: `docs/stages/KERNEL_STAGE_922.md` (35 строк), `docs/reports/control-center/DEV-04-K8-REGRESSION-922.md` (3 строки), `TEMP/stage922-dev04-task.json` (9 строк); артефакты сборки/проверок перечислены выше.
- Изменены относительно предэтапного snapshot: `CHANGELOG.md` (+6/−0 строк), `docs/roadmap/KERNEL_ROADMAP.md` (+2/−0), `docs/roadmap/KERNEL_CHECKLIST.md` (+4/−2). Исходники ОС не менялись.
