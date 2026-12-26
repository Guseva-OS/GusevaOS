# Этап 867 — DEV-04: реальный QEMU IQE при остановке E1000 DMA

**Дата:** 30 ноября 2026 года  
**Результат этапа:** PASS для ограниченного Intel VT-d QEMU сценария отказа.  
**Общая рабочая карточка DEV-04-673:** остаётся в работе.

## Цель и результат

Проверить отказное завершение CPL3 E1000 DMA после реальной передачи одного Ethernet-кадра: вызвать QEMU-generated VT-d IQE опубликованным некорректным Device-TLB descriptor и убедиться, что при отсутствии WAIT completion ядро сохраняет владельца, отображение, pin и DMA-домен в карантине.

Сценарий прошёл на свежем Intel q35/TCG QEMU образе. До инъекции E1000 передал один кадр, независимо сохранённый QEMU filter-dump: 60 байт, EtherType `0x88b5`, подпись `GUSEVA865-PRODUCTION-DMA-TX`. При teardown syscall 95 вернул `IPC_DENIED`; QEMU зафиксировал `FSTS=16` (IQE), `IQH=48`, `IQT=80`, WAIT completion `0`. Pin остался в состоянии `16`, домен и владелец удержаны в карантине, повторное освобождение заблокировано. QI runtime зафиксировал fail-closed состояние, поэтому последующая очистка lease отложена.

Итоговый `platform-report.json`: `PASS`; teardown-сценарий помечен `PASS_QUARANTINED`. Это означает успешную проверку безопасного отказа и сохранения ресурсов, а не успешный unmap или освобождение pin.

## Запуск и доказательства

```powershell
python tools/host/build.py --out TEMP/stage867-e1000-qi-iqe-intel --platform-case network-pci-lease --iommu-test vtd-dma-edu-owner-pin-finalize-qi-iqe
python tools/host/qemu_acceptance.py --build TEMP/stage867-e1000-qi-iqe-intel --iommu-profile intel --timeout 90
```

- Образ `guseva-p0.img`, SHA-256: `58c93f83a8c7348d73e11403a539258025a335bf7e2b9433e7bb446f6311f3df`.
- EFI `BOOTX64.EFI`, SHA-256: `c673fd6fe66a0b3c998f5a2525638fbfb0ec4ec02daDE4d29c87c6f9bf0a483d`.
- QEMU: 11.1.0, q35, TCG, один CPU, 128 MiB.
- Машинные свидетельства: `TEMP/stage867-e1000-qi-iqe-intel/platform-report.json`, `acceptance.json`, `boot.log`, `qemu-vtd-qi.trace`, `e1000-tx.pcap`.
- Предэтапный Git snapshot, зафиксированный перед изменениями: `62ba1bd5fa9950263bbf4b89366dd792c47c2c22`.

## Изменения

- В DMA/QI пути добавлен профиль 55: после публикации намеренно повреждённого Device-TLB descriptor ожидается именно QEMU IQE; FSTS/head/tail/completion выводятся в UART.
- При аппаратном отказе QI домен переводится в карантин как из активного, так и из остановленного состояния. Повторный reaper не пытается освобождать pin при неуспешном WAIT; runtime защёлкивает fail-closed статус.
- QEMU acceptance проверяет отказ syscall 95, сохранение owner/domain/pin, ровно один переданный кадр и отсутствие признака успешной очистки.

## Ограничения

Это однопроцессорный QEMU TCG тест с намеренно повреждённым descriptor. Он не подтверждает поведение физической NIC или физического IOMMU, SMP, восстановление QI runtime после аппаратного IQE, успешное освобождение удержанных ресурсов или полную K8-регрессию. Полная карточка DEV-04 остаётся открыта; этот этап закрывает только указанный отказной сценарий.

## Файлы этапа

Контрольный отчёт: UPDATE-48 (материал в рабочем архиве). Инвентарь файлов сборки и подтверждений: stage867-artifact-inventory.md (материал в рабочем архиве) — 82 записи, 88 строк.

| Изменённый файл | Строк |
|---|---:|
| `src/kernel/core/platform_dma.gsl` | 4209 |
| `src/kernel/core/platform_runtime.gsl` | 6156 |
| `src/kernel/core/platform_acceptance.gsl` | 2759 |
| `src/drivers/platform_network_mmio.gsl` | 119 |
| `src/kernel/arch/x86_64/platform_codegen.py` | 4715 |
| `src/boot/uefi/x86_64/uefi_entry.S` | 2004 |
| `tools/host/build_impl.py` | 840 |
| `tools/host/qemu_acceptance.py` | 6645 |
| `CHANGELOG.md` | 5744 |
| `docs/roadmap/KERNEL_CHECKLIST.md` | 1041 |
| `docs/roadmap/KERNEL_ROADMAP.md` | 278 |
| `docs/reports/control-center/DEV-04-E1000-QI-IQE-867-UPDATE-48.md` | 27 |
| `docs/stages/KERNEL_STAGE_867.md` | 56 |
