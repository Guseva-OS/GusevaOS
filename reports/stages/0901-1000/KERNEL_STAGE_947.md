# Этап 947 — DEV-04: контрольная регрессия актуального ядра после интеграции SAFE-09

**Результат: ограниченный PASS.** Свежая сборка, Intel VT-d/E1000 QEMU-приёмка и host K8 suites прошли на одном актуальном дереве. Родительский DEV-04 остаётся открытым: физические NIC/IOMMU и аппаратные VT-d QI-отказы не проверены.

## Цель и объём

После изменений BLK-01/ATA, сделанных после предыдущей контрольной K8-регрессии, проверить общие компоненты ядра и повторно пройти DEV-04 сетевой DMA-профиль. Это один контрольный этап с целевой гостевой приёмкой и полными текущими наборами compiler/kernel/integration; новых SAFE-09 сценариев этот этап не добавляет.

Предэтапный Office Git snapshot: `ad17d5b72a33672597765082d848548be346ebd1` (`office/backup/stage-snapshots`).

## Проверки

```powershell
python -X utf8 tools/host/build.py --iommu-test vtd-dma-e1000-rx-multi --platform-case network-pci-lease --out TEMP/stage947-dev04-current
python -X utf8 tools/host/qemu_acceptance.py --build TEMP/stage947-dev04-current --iommu-profile intel --timeout 120
python -X utf8 -m unittest discover -s tests/compiler -v
python -X utf8 -m unittest discover -s tests/kernel -v
python -X utf8 -m unittest discover -s tests/integration -v
```

Все команды завершились с кодом 0.

- Сборка: `build_status=success`; образ SHA-256 `b336f472be3760d5ea55a55f950dba2aa7d623bd5c91adc54ab7033b40a3b215`; EFI SHA-256 `7e55b6cd286844db2403f2947269d0434f4d21a89c18806d734f712da53a2f31`.
- QEMU 11.1.0, q35/TCG, UEFI, 128 MiB, 1 CPU, Intel VT-d. `boot-report.json`: `result=PASS`, CPU halted. Два E1000 TX-кадра по 60 B захвачены в pcap; три RX-кадра по 60 B через три дескриптора дошли до CPL3 listener. QI WAIT и освобождение DMA pin подтверждены. После сценария все 8 PCI-функций имеют Bus Master disabled, readback errors=0.
- Compiler: **41/41 PASS**.
- Kernel: **166/166 PASS** (537.867 s); включённые SAFE-05 differential fuzz проверки также завершились PASS.
- Integration: **26/26 PASS**.

## Ограничения

Это программная регрессия на UP/QEMU TCG. Она не доказывает физическую работу NIC/IOMMU, реальные аппаратные QI failure/timeout, физический DMA teardown или SMP. DEV-04 поэтому не закрывается.

После этапа выполнена сверка файлов с предэтапным snapshot. У 17 отслеживаемых исходников и тестов нормализованное содержимое совпадает; 36 отличающихся путей — созданные тестами `__pycache__/*.pyc`. В рабочем дереве также есть три неотслеживаемых исходника, которых нет в snapshot, поэтому сравнение с snapshot не доказывает их неизменность и не позволяет приписать их появление этапу 947. Исходники этапа не редактировались; проверка и её границы указаны здесь явно.

## Артефакты

- Сборка и QEMU: `TEMP/stage947-dev04-current/` — 66 файлов, 43 658 652 B; образ 17 825 792 B, EFI 1 787 392 B, boot-report 52 070 B, build-report 30 085 B, boot.log 22 544 B, `e1000-tx.pcap` 404 B.
- Полные журналы команд: `work/stage947-build.log` (245 строк), `work/stage947-qemu.log` (950 строк), `work/stage947-compiler.log` (207 строк), `work/stage947-kernel.log` (268 строк), `work/stage947-integration.log` (31 строк). Эти локальные логи/артефакты исключены из Office Git snapshot.

## Файлы этапа

- Созданы: `docs/stages/KERNEL_STAGE_947.md` (43 строки), `docs/reports/control-center/DEV-04-K8-REGRESSION-947.md` (см. число строк в реестре Control Center).
- Изменены: `docs/roadmap/KERNEL_CHECKLIST.md`, `docs/roadmap/KERNEL_ROADMAP.md`, `CHANGELOG.md`; дельты относительно snapshot перечислены в отчёте Control Center. Код ядра и тесты не изменялись.
