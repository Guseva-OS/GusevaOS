# Этап 880 — DEV-04: fail-closed при недопустимом owner status

**Дата:** 30 ноября 2026 года  
**Результат:** PASS в свежем headless Intel q35/TCG QEMU; DEV-04-660 остаётся в работе.

## Предэтапный Office snapshot

`f362add60cb112821db40b43f87d10468e1fd330`, ветка `backup/stage-snapshots`, отправлен до изменений этапа 880.

## Проверка и результат

В owner-bound QI IQE recovery guest временно заменяет lifecycle status домена на `1` (не входит в разрешённые recovery состояния 2, 3, 6) и вызывает recovery. Вызов отказал до мутации runtime latch, FSTS/IQE, IQH/IQT, descriptor/WAIT slots и completion. Исходный status восстановлен и проверен readback; затем корректный owner завершил recovery и WAIT.

`python -m py_compile tools/host/qemu_acceptance.py` — PASS. Свежая сборка — SUCCESS: `network-pci-lease`, 3 компонента, `vtd-dma-edu-owner-pin-finalize-qi-iqe`. Headless QEMU acceptance — PASS (`q35`, TCG, 128 MiB, 1 CPU). Host acceptance требует новые status markers; JSON подтверждает отказ без изменений, readback, owner retry, `FSTS=0`, completion=1 и освобождение pin/domain после WAIT. Независимый filter-dump содержит ожидаемый 60-байтовый Ethernet-кадр.

EFI: 1 702 912 байт, SHA-256 `3a6373855e2d12c4399e44aeaf081fcb983dba5fe9fc487a519074a9a09d60d8`. Образ: 17 825 792 байта, SHA-256 `17a528d41f077ec953d835fc66816a6a57b529c38f80584166fffe20c15e6547`.

## Границы

Проверен только недопустимый status=1. Допустимый, но неверный BDF остаётся отдельным открытым вопросом: текущий recovery проверяет его диапазон, но в этом пути не получает независимый expected BDF. Полная K8 после тестовых изменений, физические NIC/IOMMU и SMP не проверялись. DEV-04 остаётся открытым.

## Файлы

| Путь | Назначение | Изменение / размер |
|---|---|---:|
| `src/kernel/core/platform_dma.gsl` | Гостевой отказ при owner status=1, восстановление fixture и проверка отсутствия мутаций | +35 / −2 строки; 4 650 строк |
| `tools/host/qemu_acceptance.py` | Обязательные status markers и JSON evidence | +6 / −0 строк; 6 703 строки |
| `docs/stages/KERNEL_STAGE_880.md` | Этот отчёт | 38 строк |
| `docs/reports/control-center/DEV-04-QI-OWNER-STATUS-880.md` | Краткая история карточки | 11 строк |
| `TEMP/stage880-bad-owner-status/build/build-report.json` | Fingerprint сборки | 243 строки; 29 744 байта |
| `TEMP/stage880-bad-owner-status/build/platform-report.json` | Результаты гостевой приёмки | 179 строк; SHA-256 `a57718b4f514668b8a7cc5d22df936418645e1f550ca22a12807df528b5d7de4` |
| `TEMP/stage880-bad-owner-status/build/iommu-discovery-intel-boot.log` | UART гостевого запуска | 478 строк; SHA-256 `20b17d87728903affe175af61de522d0dda5dd789a796fb678b5ee5cb04a6ca6` |
| `TEMP/stage880-bad-owner-status/build/e1000-tx.pcap` | Независимый захват кадра | 100 байт; один кадр 60 байт |
| `TEMP/stage880-bad-owner-status/qemu-acceptance.log` | Итоговая host acceptance | 944 строки; SHA-256 `a13ea7081c5e0fb0cb669b6ba9c46532eab62daff25c26700a439c5fce7e6b4e` |
| `CHANGELOG.md` | История этапа 880 | обновлён |
| `docs/roadmap/KERNEL_CHECKLIST.md` | Этап 880 завершён; родитель DEV-04 открыт | обновлён |
| `docs/roadmap/KERNEL_ROADMAP.md` | Текущая точка перенесена на этап 880 | обновлён |
| `work/control-center/offline-data.js`, `offline-state.js` | Автономные данные Control Center | генерируемые файлы, по 1 строке |
