# Этап 759 — DEV-04: гостевой PMM DMA teardown через VT-d QI/WAIT

**Дата:** 28 ноября 2026 года  
**Результат:** PASS для целевого QEMU EDU/Intel VT-d сценария; DEV-04 и UI-09 остаются частичными.

## Что проверено

Собран отдельный тестовый профиль `vtd-dma-gsl-pmm-teardown`. В QEMU q35 с Intel VT-d и устройством EDU `00:04.0` гостевой код прошёл последовательность:

1. PMM выделил физический кадр `0x0010f000` ниже 64 МиБ; CPL3/GSL путь подготовил входной и выходной кадры и проверил учёт PMM.
2. GSL отобразил выходной кадр в IOVA `0x07001000`; тестовый EDU выполнил DMA и записал `0xdeadbeef`.
3. Проверка изоляции подтвердила разрешённое чтение и отказ записи в read-only IOVA.
4. Requester остановлен: PCI Bus Master выключен. GSL mapping снят и домен помещён в карантин.
5. Гостевой путь выполнил queued invalidation и дождался завершения WAIT; после этого контекст домена был отсоединён.
6. Только после отсоединения контекста PMM освободил кадр. QMP-снимок до возможного повторного использования подтвердил снятый бит bitmap и восстановленные счётчики свободных/live кадров.

Итоговый QEMU отчёт: `pmm_dma_teardown.result=PASS`; кадр `0x0010f000`, IOVA `0x07001000`, payload `0xdeadbeef`, `frame_released_after_context_detach=true`, `release_snapshot_before_frame_reuse=true`, `bitmap_clear=true`, `free_live_counts_restored=true`. Очередь QI и PMM evidence сохранены рядом с отчётом.

## Команда и артефакты

```powershell
python tools/host/build.py --iommu-test vtd-dma-gsl-pmm-teardown --platform-case 'рабочий-стол' --out TEMP/stage759-pmm-dma-qemu-rev11
python tools/host/qemu_acceptance.py --build TEMP/stage759-pmm-dma-qemu-rev11 --iommu-profile intel --timeout 90
```

Обе команды завершились успешно; `acceptance.exit.txt` содержит `0`. Отчёты, трасса QI, гостевые логи, QMP snapshots, EFI и образ находятся в инвентаре этапа (материал в рабочем архиве). SHA-256 EFI: `fcc4191dbab70ca398ebcf3dbeb2b18f80a44dc047d0ac88735989caa12cde0c`; дискового образа: `2507beef851f8e404aef816d369dec43c58fab0b561203a5d709382a105611c5`.

**Предэтапный Office Git snapshot:** `2ad23e0c6d35997f120bf9283c7cbb86bdf3192d` (`backup/stage-snapshots`).

## Границы результата

Это адресная проверка тестового EDU в QEMU и Intel VT-d модели на одном CPU. Она подтверждает связку PMM → GSL IOVA → DMA → Bus Master stop → unmap/quarantine → QI/WAIT → context detach → PMM release. Она не подтверждает физическую NIC, реальный компьютер, производительный или общий DMA-драйвер, сетевой обмен, SMP, полную K8-регрессию либо завершение DEV-04/UI-09. Эти пункты остаются открытыми.

## Файлы

Назначение, размеры и число строк файлов этапа приведены в инвентаре (материал в рабочем архиве).
