# Этап 875 — DEV-04: отказ recovery при неверной сигнатуре DMA registry

**Дата:** 30 ноября 2026 года  
**Результат:** PASS в свежем Intel q35/TCG QEMU профиле; DEV-04-660 остаётся в работе.

## Предэтапный Office snapshot

`3c42ea94df40ca895d13e8c91563c2e207efb9a4` (`office/backup/stage-snapshots`). Snapshot отправлен до изменения исходников этапа 875.

## Изменение и результат

В существующем QI IQE recovery-профиле добавлена отказная попытка с нулевой signature DMA registry. Тест сравнивает до и после вызова runtime latch, IQE/FSTS, IQH/IQT, оба QI-слота и completion. После отказа восстанавливается исходная signature; acceptance отдельно требует подтверждение readback. Только затем действительный owner повторяет recovery.

QEMU host acceptance PASS. JSON отмечает `invalid_registry_signature_recovery_refused=true`, `invalid_signature_refusal_preserved_runtime_iqe_ring_completion=true` и `registry_signature_restored_before_retry=true`. Действительный owner после этого получил успешный QI WAIT, FSTS=0, completion=1; pin и DMA-domain освобождены после завершения WAIT. Независимый QEMU filter-dump содержит один ожидаемый 60-байтовый кадр.

## Границы

Проверена только нулевая signature в одном single-CPU Intel q35/TCG сценарии. Версия реестра, ёмкость/число слотов, BDF и owner status ещё требуют отрицательных сценариев. Полная K8-регрессия после последних изменений не повторялась; физические NIC/IOMMU и SMP не проверялись. DEV-04 открыт.

## Файлы этапа

| Файл | Назначение | Изменение / размер |
|---|---|---:|
| `src/kernel/core/platform_dma.gsl` | Гостевой invalid-signature refusal, read-only проверка и восстановление fixture | +35 / −2 строки; 4 486 строк |
| `tools/host/qemu_acceptance.py` | Обязательные маркеры и JSON-поля acceptance | +6 / −0 строк; 6 673 строки |
| `docs/stages/KERNEL_STAGE_875.md` | Этот отчёт | 27 строк |
| `docs/reports/control-center/DEV-04-QI-REGISTRY-SIGNATURE-875.md` | Краткий отчёт карточки | 8 строк |
| `TEMP/stage875-bad-signature/build/build-report.json` | Fingerprint свежей сборки | 243 строки |
| `TEMP/stage875-bad-signature/build/platform-report.json` | Гостевые результаты и проверки refusal | 164 строки; SHA-256 `b56f56d241b620388ea39b9e1d01d03659f3d9d52f5b28ac61d705c708855939` |
| `TEMP/stage875-bad-signature/build/iommu-discovery-intel-boot.log` | UART загрузки и теста | 413 строк; SHA-256 `42dfade3932d099ac059482c9f604c8c89b0d149d4b5d3b9c4bcbc5576cb4c12` |
| `TEMP/stage875-bad-signature/qemu-acceptance.log` | Итоговая host acceptance | 864 строки; SHA-256 `8490592aef38b1b77a6e5148c97fd95ce6e205776758cfb2e2bda28cb34640f9` |
| `TEMP/stage875-bad-signature/build/e1000-tx.pcap` | QEMU filter-dump ожидаемого кадра | 100 байт, один кадр 60 байт |
| `CHANGELOG.md` | История этапа | обновлён |
| `docs/roadmap/KERNEL_CHECKLIST.md` | Этап 875; DEV-04 остаётся открытым | обновлён |
| `docs/roadmap/KERNEL_ROADMAP.md` | Текущая точка этап 875 | обновлён |
| `work/control-center/offline-data.js`, `offline-state.js` | Автономная копия Control Center | по 1 строке, генерируемые данные |

EFI SHA-256 `65fd92d46c7c4470465d82be6ccaa019871b361261d58978d156a2e617ca5a87`; образ SHA-256 `8d6a7b75ff6fb0be626a8c1aaaa490254abf79128fd264560452acc807be7b67` (17 825 792 байта).