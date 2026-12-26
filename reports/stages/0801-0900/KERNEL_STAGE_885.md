# Этап 885 — DEV-04: матрица отказа QI recovery по owner status

**Дата:** 30 ноября 2026 года  
**Результат:** PASS в целевом Intel q35/TCG QEMU-профиле. DEV-04 остаётся в работе.

## Предэтапный Office Git snapshot

Перед изменениями отправлен snapshot `6d1d080d1e7bd53a10abd936072c29a5dd89648e` в `office/backup/stage-snapshots`.

## Что изменено

- В GSL acceptance добавлен общий тестовый помощник, который временно меняет owner status и проверяет отказ восстановления до любых изменений QI.
- Существующий отказ status=1 сохранён. Новая матрица охватывает неразрешённые значения `0`, `4`, `5`, `7` и максимум `u64` (`18446744073709551615`). Разрешённые исходные состояния owner `2/3/6` принимаются тестовым помощником и восстанавливаются после каждого случая.
- Для каждого теста проверяются неизменность owner record во время отказа, runtime state, QIES/FSTS, IQH/IQT, descriptor, WAIT и completion; после проверки исходный owner status восстанавливается и сверяется.
- Host acceptance требует по одному маркеру каждого из пяти значений, пять отказов без изменения состояния и пять восстановлений; `platform-report.json` содержит матрицу и агрегированные булевы результаты.
- Production DMA/QI ABI и политика ядра не менялись; изменена гостевая acceptance-проверка и проверка её результата на хосте.

## Проверки

- `python -X utf8 -m py_compile tools/host/qemu_acceptance.py` — PASS.
- Целевая сборка `python -X utf8 tools/host/build.py --out TEMP/stage885-owner-status/build --platform-case network-pci-lease --iommu-test vtd-dma-edu-owner-pin-finalize-qi-iqe` — SUCCESS, 3 компонента.
- `python -X utf8 tools/host/qemu_acceptance.py --build TEMP/stage885-owner-status/build --timeout 90 --ram 128 --iommu-profile intel` — PASS, QEMU 11.1.0, q35/TCG, Intel VT-d profile, 128 MiB, 1 CPU.
- Структурированный гостевой отчёт: `owner_status_matrix=[0,4,5,7,18446744073709551615]`; отказ, сохранение состояния, восстановление status и общий критерий — `true`.
- После матрицы правильный owner прошёл retry WAIT: `retry_wait_completion=1`, `final_fsts=0`; pin/domain освобождены только после WAIT.
- Контрольный PCAP содержит один тестовый кадр `GUSEVA865-PRODUCTION-DMA-TX` длиной 60 байт. Это подтверждение QEMU-профиля; физический NIC/VT-d, реальные аппаратные QI ошибки и SMP не подтверждены.
- Предыдущий прогон полного K8 — этап 884. На этом этапе выполнена целевая QEMU приёмка, но полный K8 после тестовой правки повторно не запускался.

## Артефакты

| Путь | Результат | Строки / размер |
|---|---|---:|
| `src/kernel/core/platform_dma.gsl` | Матрица отказа и общий acceptance helper | +76 / −4 строк; 4 824 строки |
| `tools/host/qemu_acceptance.py` | Проверка пяти маркеров каждого статуса и структурированный результат | +10 / −0 строк; 6 723 строки |
| `docs/stages/KERNEL_STAGE_885.md` | Этот отчёт | 45 строк; 5,896 байт |
| `docs/reports/control-center/DEV-04-QI-OWNER-STATUS-MATRIX-885.md` | История этапа карточки DEV-04-660 | 11 строк; 1,203 байт |
| `TEMP/stage885-owner-status/build-final.log` | Финальная целевая сборка | 243 строк; 29,987 байт |
| `TEMP/stage885-owner-status/qemu-final.log` | Финальная QEMU-приёмка с пятью статусами | 1074 строк; 60,711 байт |
| `TEMP/stage885-owner-status/qemu-r2.log` | Промежуточный отказ: тестовый helper слишком строго требовал исходный status=2 | 498 строк; 25,098 байт |
| `TEMP/stage885-owner-status/build/BOOTX64.EFI` | EFI образ | 1,712,128 байт; SHA-256 `c308af05f19a6feccca12d03de6039a318e3e9506ec6485aa606a1a9b3c57101` |
| `TEMP/stage885-owner-status/build/guseva-p0.img` | Образ финальной QEMU-приёмки | 17,825,792 байт; SHA-256 `1d7bb08c4ef7d8924eaee894b200cb5bacc4c81aac76fd3cb675003e3bc9aa7c` |
| `TEMP/stage885-owner-status/build/build-report.json` | Fingerprint целевой сборки | 243 строк; 29,744 байт |
| `TEMP/stage885-owner-status/build/platform-report.json` | Гостевые результаты recovery/QI | 194 строк; 7,260 байт |
| `TEMP/stage885-owner-status/build/iommu-discovery-intel-boot.log` | UART гостевого запуска | 593 строк; 28,930 байт |
| `TEMP/stage885-owner-status/build/e1000-tx.pcap` | Захват тестового кадра | 100 байт |
| `TEMP/stage885-owner-status/build/` | Все файлы целевого образа, UART, QMP и промежуточные данные | 66 файлов; 42,208,078 байт |
