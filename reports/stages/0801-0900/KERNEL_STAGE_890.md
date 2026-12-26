# Этап 890 — DEV-04: E1000 fail-closed без Intel VT-d после добавления RX

**Дата:** 30 ноября 2026 года  
**Статус:** PASS, целевой no-IOMMU Intel q35/TCG QEMU. Родитель DEV-04 остаётся в работе.  
**Граница доказательства:** один vCPU, QEMU TCG; подтверждён ранний отказ DMA и отсутствие RX/TX ring MMIO в этом профиле. Это не проверка передачи пакетов, физического NIC/VT-d, SMP или полной K8-регрессии.

## Предэтапный backup

До изменений создан и проверен удалённый Office Git snapshot `64a55578fa525a14f6cf19afab75324fdeafeb16` (`890 — E1000 RX fail-closed без Intel VT-d`).

## Что изменено

Host acceptance теперь отдельно собирает факты о E1000 RX MMIO-записях, `RX ring ready` и RX PASS-маркере. В no-IOMMU профиле наличие RX/TX ring-записей либо ложного RX PASS завершает приёмку ошибкой. В текстовом scope no-IOMMU результата явно указано, что кольца не затронуты и ни TX, ни RX ingress не выполнялись.

Это закрепляет существующий путь отказа: драйвер пробует подготовить DMA, syscall 92 отклоняет создание домена без Intel VT-d, syscall 93 не выдаёт pin/IOVA, поэтому ветка `dma_activate == 0` не выполняет конфигурацию RX/TX колец и PCI Bus Master не включается.

## Приёмка

```powershell
python tools/host/build.py --out TEMP/stage890-e1000-rx-no-iommu --platform-case network-pci-lease --iommu-test vtd-dma-edu-owner-pin-finalize
python tools/host/qemu_acceptance.py --build TEMP/stage890-e1000-rx-no-iommu --iommu-profile none --timeout 45
```

| Проверка | Результат |
|---|---|
| Свежая EFI-сборка | PASS; EFI `1,722,880` байт, disk image `17,825,792` байт |
| QEMU | PASS; QEMU 11.1, q35/TCG, 128 MiB, один vCPU; host acceptance exit code 0 |
| DMA domain | syscall 92 дважды вернул `IPC_DENIED` без Intel VT-d root/context; domain handle отсутствует |
| Pin/IOVA | syscall 93 вернул `IPC_DENIED`; opaque pin handle и IOVA отсутствуют; translation выключен |
| E1000 RX/TX rings | Host acceptance не обнаружил ни TX MMIO write, ни RX MMIO write, ни `RX ring ready`/RX PASS; гостевой TX probe получил отказ до конфигурации кольца |
| Устройства и ресурсы | PCI Bus Master не активировался; pin ledger пуст, `faults=0` |
| Образ SHA-256 | `2023319881a859cef24464ebda15ada9320ea364d3ddf12994421f12b1958189` |

Отчёт JSON: `work/stage890-qemu-no-iommu.json`. Образ: `TEMP/stage890-e1000-rx-no-iommu/`.

## Ограничения

Профиль доказал fail-closed при отсутствии Intel VT-d: RX/TX ring не настраивались, кадр не принимался и syscall 90 не вызывался. Это не доказывает RX-поведение на физической карте. Полная K8-регрессия после этого изменения не запускалась; DEV-04 остаётся открытым.

## Файлы этапа

| Файл | Назначение | Строк |
|---|---|---:|
| `tools/host/qemu_acceptance.py` | Запрет ложного PASS и обнаружение RX/TX ring MMIO в no-IOMMU профиле | 6 734 |
| `src/drivers/platform_network_mmio.gsl` | CPL3 E1000 DMA-клиент; RX/TX ветви защищены успешной активацией DMA | 213 |
| `src/kernel/core/platform_runtime.gsl` | RX/TX MMIO-политика и гостевые маркеры | 6 210 |
| `docs/stages/KERNEL_STAGE_890.md` | Отчёт этапа | 38 |
| `docs/reports/control-center/DEV-04-E1000-NO-IOMMU-890.md` | Отчёт для Control Center | 23 |
| `docs/roadmap/KERNEL_CHECKLIST.md` | Чек-лист разработки | 991 |
| `docs/roadmap/KERNEL_ROADMAP.md` | Дорожная карта | 217 |
| `CHANGELOG.md` | Журнал изменений | 3 991 |

Предэтапный snapshot: `64a55578fa525a14f6cf19afab75324fdeafeb16`.
