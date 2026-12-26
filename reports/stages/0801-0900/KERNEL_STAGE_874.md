# Этап 874 — DEV-04: stale-generation refusal до QI recovery

**Дата:** 30 ноября 2026 года  
**Результат:** PASS в адресном native lifecycle и свежем Intel q35/TCG QEMU; DEV-04-660 остаётся в работе.

## Предэтапный Office snapshot

`cb04309a366a6569720e49636d21be9e1ab4330a` (`office/backup/stage-snapshots`). Снимок создан и отправлен до изменения исходников этапа 874.

## Изменение и доказательство

В профиль `vtd-dma-edu-owner-pin-finalize-qi-iqe` добавлена промежуточная recovery-попытка с тем же слотом, но увеличенным на одно поколение opaque descriptor. Гость обязан проверить отказ и неизменность:

- QI runtime latch остаётся в состоянии 4, исходный IQE остаётся установлен;
- IQH/IQT не меняются;
- descriptor, WAIT и completion остаются побайтно прежними.

Только после этого профиль повторяет recovery с действительным owner/generation. Host acceptance требует оба новых маркера stale-generation refusal и preservation; JSON отчёт фиксирует их отдельными булевыми полями.

## Проверки

- `python -m unittest tests.kernel.test_platform.PlatformTests.test_dma_domain_lifecycle -v` — PASS, 1/1 за 22.488 с. Проверки DMA/QI owner leases, stale handles и lifecycle прошли.
- Сборка `network-pci-lease`, `vtd-dma-edu-owner-pin-finalize-qi-iqe`, 3 компонента — SUCCESS. EFI 1 693 184 байта, SHA-256 `6e4c54ed0ab10903c7fda246dd01c074de369a0b3013495f70d966a9b4bbf062`; образ 17 825 792 байта, SHA-256 `952d5ffcc4a103dd737939ecedbcc3aa9e2f64c12b962e558061e988f9138a09`.
- Headless Intel q35/TCG QEMU acceptance — PASS. Отчёт `PASS_QEMU_IQE_RECOVERED`: foreign-owner отказ и stale-generation отказ сохранили runtime/IQE/ring/completion; действительный owner восстановил descriptor и WAIT, FSTS стал 0, completion стал 1, pin/domain освобождены после WAIT.
- QEMU filter-dump подтвердил один ожидаемый Ethernet-кадр длиной 60 байт (`0x88b5`, `GUSEVA865-PRODUCTION-DMA-TX`).
- `python -m py_compile tools/host/qemu_acceptance.py` — PASS.

## Границы

Это конкретный отказ по устаревшему поколению в одном owner-bound UP QEMU сценарии с эмулируемым VT-d. Полная матрица повреждённых signature/version/slot/status/BDF ещё не пройдена; полная K8-регрессия после тестовой правки этапа 874 не запускалась. Физические NIC/IOMMU и SMP не проверялись. DEV-04 остаётся открытым.

Повторно приложенный в этом ходе UART-файл совпадает SHA-256 с уже сохранённым журналом этапа 870; новых событий для этапа 874 он не добавляет.

## Файлы этапа

| Файл | Назначение | Изменение / размер |
|---|---|---:|
| `src/kernel/core/platform_dma.gsl` | Гостевой отказ stale generation и проверка отсутствия мутаций | +29 / −2 строки; 4 453 строки |
| `tools/host/qemu_acceptance.py` | Требования к маркерам и JSON evidence | +4 / −0 строк; 6 667 строк |
| `docs/stages/KERNEL_STAGE_874.md` | Этот отчёт | 37 строк |
| `docs/reports/control-center/DEV-04-QI-STALE-GENERATION-874.md` | Краткий отчёт карточки | 8 строк |
| `TEMP/stage874-qi-stale-generation/native-test.log` | Нативная адресная проверка | 22 строки, SHA-256 `d1f655adc4f5b36fbf7975dd986723e154fd9fe7d3271f0e9e1c0df88c225412` |
| `TEMP/stage874-qi-stale-generation/build/build-report.json` | Fingerprint сборки | 243 строки |
| `TEMP/stage874-qi-stale-generation/build/platform-report.json` | Гостевой результат и stale-generation evidence | 161 строка, SHA-256 `4f8ba63291c5904b5c842bc4d029bfcded57fe39ab69a387a2873926a83d2554` |
| `TEMP/stage874-qi-stale-generation/build/iommu-discovery-intel-boot.log` | UART сценария | 400 строк, SHA-256 `96c4158c1f5ce9d8b34a620b70f54c9c8fd6c7c6111289f7b21db36285a7a7d7` |
| `TEMP/stage874-qi-stale-generation/qemu-acceptance.log` | Итоговая host acceptance | 848 строк |
| `CHANGELOG.md` | История результата этапа | обновлён |
| `docs/roadmap/KERNEL_CHECKLIST.md` | Запись этапа; DEV-04 остаётся открытым | обновлён |
| `docs/roadmap/KERNEL_ROADMAP.md` | Текущая точка | обновлён |
| `work/control-center/offline-data.js` | Автономная копия реестра и этапов | 1 строка |
| `work/control-center/offline-state.js` | Состояние автономной панели | 1 строка |
