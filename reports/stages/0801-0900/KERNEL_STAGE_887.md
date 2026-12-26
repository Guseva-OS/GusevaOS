# Этап 887 — DEV-04: повторная E1000 TX передача двумя дескрипторами

**Дата:** 30 ноября 2026 года  
**Результат:** PASS для целевого Intel q35/TCG профиля и отрицательного no-IOMMU профиля. Родительская карточка DEV-04 остаётся в работе.

## Предэтапный backup

Перед изменениями создан Office Git snapshot: `5eac1f541888bada3f514f5cf9941dff1c30b1f8`.

## Что изменено

- Для `vtd-dma-edu-owner-pin-finalize` сборщик выбирает внутренний acceptance mode 57. Он подготавливает QI runtime с отложенной активацией и пропускает отдельный kernel DMA fixture, который заранее включал глобальный VT-d и конфликтовал с owner-bound CPL3 тестом.
- CPL3 E1000-драйвер в mode 747 теперь заполняет два TX descriptor, выставляет TDT=2 и ждёт DD для обоих дескрипторов. Fault-профили 748/749 сохраняют одиночную передачу, чтобы не отправлять повторный пакет в сценариях отказа teardown.
- Исправлено условие ожидания: оно сравнивает TDT с ожидаемым значением режима (2 для штатного, 1 для fault-профиля), иначе передача двух элементов вообще не начинала опрос завершения.
- В UI-09 acceptance штатный код завершения CPL3-компонента 0 снова является ожидаемым результатом; для него проверяется marker 74701.
- QEMU host acceptance берёт профиль из `build_info`, а не из несуществующего аргумента CLI. Финальная общая проверка больше не требует тестовый IQE recovery, относящийся только к mode 55; сам профиль 55 сохраняет собственные проверки.

## Подтверждение

Целевая сборка `network-pci-lease` завершилась успешно. Один и тот же образ прошёл:

| Профиль | Результат | Проверенное поведение |
|---|---|---|
| Intel VT-d, QEMU q35/TCG | PASS | CPL3 syscall 92–98 подготовили owner-bound domain и pin; два E1000 TX descriptor завершились с DD; TDT=2; Bus Master и очередь остановлены; QI WAIT завершён до освобождения pin; QEMU filter-dump независимо поймал два Ethernet кадра по 60 байт. `faults=0`. |
| Нет IOMMU | PASS | Подготовка domain отказала `IPC_DENIED`; DMA pin и IOVA не опубликованы, Bus Master не включён, TX ring не тронут, пакет не отправлялся. `faults=0`. |

Оба запуска: QEMU 11.1.0, q35, TCG, 128 MiB, один CPU; SHA-256 disk image `d4620c63e27942fbe884c446013fd2600876b66f72df98a857755dbf6941a039`. Intel UART: оба descriptor status=1, TX completion result=0, `UI-09-747PASS`.

## Границы результата

Это targeted QEMU TCG acceptance, не физический сетевой адаптер или физический VT-d. Полная K8 после этих изменений, SMP и межкомпьютерный сетевой обмен не проверялись. Поэтому PASS этапа не закрывает DEV-04 или всю UI-09.

## Изменённые файлы

Указан полный текущий объём файлов, не число добавленных строк.

| Файл | Назначение | Строк |
|---|---|---:|
| `src/drivers/platform_network_mmio.gsl` | Два дескриптора и ожидание обоих DD | 142 |
| `src/kernel/core/platform_acceptance.gsl` | Раздельный профиль с отложенной активацией VT-d | 2 739 |
| `src/kernel/core/platform_runtime.gsl` | Фиксация TX статусов и корректная UI-09 приёмка | 6 172 |
| `tools/host/build_impl.py` | Выбор внутреннего режима 57 для целевого теста | 846 |
| `tools/host/qemu_acceptance.py` | Разбор профиля, ожидание 2 кадров и корректный exit code | 6 727 |
| `docs/roadmap/KERNEL_CHECKLIST.md` | Статус этапа и открытые ограничения | 1 065 |
| `docs/roadmap/KERNEL_ROADMAP.md` | Актуальная точка 887 | 309 |
| `CHANGELOG.md` | Запись результата | 5 841 |
| `docs/stages/KERNEL_STAGE_887.md` | Этот отчёт этапа | 58 |
| `docs/reports/control-center/DEV-04-E1000-TX-RING-REUSE-887.md` | История карточки DEV-04 | 12 |

## Артефакты

- Сборка и раздельные QEMU результаты: `TEMP/stage887-e1000-tx-ring-reuse/`.
- Intel отчёт: `boot-report-intel.json`, `platform-report-intel.json`, `boot-intel.log`, `e1000-tx.pcap`.
- Отказ без IOMMU: `boot-report-no-iommu.json`, `platform-report-no-iommu.json`, `boot-no-iommu.log`.
- Образ: `guseva-p0.img` SHA-256 `d4620c63e27942fbe884c446013fd2600876b66f72df98a857755dbf6941a039`; EFI `BOOTX64.EFI` — 1,713,664 байта.
- Целевая команда: `python tools/host/build.py --platform-case network-pci-lease --iommu-test vtd-dma-edu-owner-pin-finalize --out TEMP/stage887-e1000-tx-ring-reuse`.
- QEMU команда: `python tools/host/qemu_acceptance.py --build TEMP/stage887-e1000-tx-ring-reuse --iommu-profile intel --timeout 60` и тот же запуск с `--iommu-profile none`.

