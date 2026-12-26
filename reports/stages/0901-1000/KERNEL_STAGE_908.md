# Этап 908 — DEV-04: AMD IVRS discovery и fail-closed DMA

**Дата:** 1 декабря 2026 года  
**Статус:** PASS для обнаружения IVRS и безопасного отключения DMA в QEMU AMD-IOMMU профиле. Это не реализация AMD-Vi runtime и не физическая приёмка.  
**Предэтапный Office Git snapshot:** `8fc7baddb32eb903eb78119eb8a912341ffd20b9` (`908 — DEV-04: AMD IVRS discovery и fail-closed DMA`).

## Цель

Проверить, что AMD IVRS, обнаруживаемая загрузчиком, не трактуется ядром как Intel VT-d и не включает DMA remapping без соответствующей реализации AMD-Vi.

## Результат

- QEMU 11.1.0, профиль `amd`, устройство `amd-iommu`: таблица IVRS принята, обнаружено 2 блока.
- Отчёт машины помечает путь как `discovery_only=true`; `iommu_enabled=false`, `dma_remapping_enabled=false`, `enabled_during_test=false`.
- Ядро выбирает `vtd_base` только для `iommu_kind == 1` (Intel DMAR). Для AMD IVRS runtime VT-d/QI не активируется.
- Загрузочный журнал подтвердил `PCI-DMA: запрещено bus mastering=6` и `VT-d unavailable; QI runtime remains disabled`. Отчёт QEMU завершился PASS; GUP1, ввод и кадр также прошли в этом прогоне.
- Использовался уже собранный образ SHA-256 `656419df71cdb0cab0e8db8871ca5973fd2ab14070360fbcd2845ecfd8e64715`; исходники ядра на этом этапе не менялись.

## Граница приёмки

PASS означает только корректное обнаружение AMD IVRS и fail-closed поведение в QEMU. AMD-Vi таблицы команд, invalidation queue, домены и положительный DMA путь не реализованы и не проверялись. Физическая машина, её IOMMU и NIC не тестировались. Для положительной DMA-приёмки нужен либо отдельный AMD-Vi runtime, либо тестовая платформа с Intel VT-d. DEV-04 остаётся частичным и первым открытым пунктом; SMP остаётся вне однопроцессорного контракта KERNEL 1.0.

## Артефакты

QEMU отчёты и снимок сохранены в `TEMP/stage908-amd-ivrs/`: `iommu-discovery-amd-report.json`, `interactive-report.json`, `boot.log`, `build-report.json`, `qemu.stderr.log`, `screen.png`.

