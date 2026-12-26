# Этап 883 — DEV-04: границы индекса владельца в QI recovery

**Дата:** 30 ноября 2026 года  
**Результат:** PASS в целевом Intel q35/TCG QEMU профиле; общий DEV-04 остаётся открытым.

## Предэтапный Office Git snapshot

До изменений отправлен snapshot `743a5240a52a8925ca9c45fee1c89b71512feab5` в `office/backup/stage-snapshots`.

## Изменения

- В гостевой fault-сценарий QI IQE recovery добавлены два неверных opaque owner index: `0` и `slots + 1`.
- Для каждого отказа гость проверяет `runtime=4`, сохранение IQE, IQH/IQT, descriptor, WAIT и completion. После обеих проверок действительный owner восстанавливает очередь, получает WAIT и освобождает pin/domain.
- Host acceptance теперь требует четыре точных маркера этих отказов. `platform-report.json` также включает отдельные булевы результаты для каждого индекса и сохранности состояния.
- Production recovery ABI и правила работы ядра не менялись; добавлены гостевые проверки и представление их результата.

## Проверки

- Целевая сборка: `python -X utf8 tools/host/build.py --out TEMP/stage883-qindex/build --platform-case network-pci-lease --iommu-test vtd-dma-edu-owner-pin-finalize-qi-iqe` — PASS, 3 компонента.
- `python -X utf8 -m py_compile tools/host/qemu_acceptance.py` — PASS.
- Финальная приёмка: `python -X utf8 tools/host/qemu_acceptance.py --build TEMP/stage883-qindex/build --timeout 90 --ram 128 --iommu-profile intel` — PASS, QEMU 11.1.0, q35/TCG, 128 MiB, 1 CPU.
- Гостевой JSON подтверждает `over_slot_index_recovery_refused=true`, `zero_slot_index_recovery_refused=true`, сохранение runtime/IQE/ring/completion для обоих отказов, `retry_wait_completion=1`, `pin_released_after_wait=true`, `domain_released_after_wait=true`.
- QEMU acceptance сохранил один E1000 Ethernet кадр длиной 60 байт с ожидаемой тестовой сигнатурой; pcap — 100 байт.
- Первичный QEMU запуск после изменения host acceptance прошёл до расширения JSON полей. Следующий вызов корректно отказал до старта QEMU из-за устаревшего fingerprint скрипта; образ пересобран, финальный запуск выше прошёл на актуальном fingerprint.

## Границы

Это адресная проверка повреждённого индекса внутри QI recovery, а не полная K8-регрессия после тестовой правки. Полная K8 контрольная точка зафиксирована предыдущим этапом 882. Этот этап не подтверждает SMP, физические NIC/IOMMU или реальные аппаратные VT-d ошибки. DEV-04 не закрывается.

## Файлы и артефакты

| Путь | Результат | Строки / размер |
|---|---|---:|
| `src/kernel/core/platform_dma.gsl` | Два гостевых отказных случая индекса слота | +56 / −2 строк; 4 752 строки |
| `tools/host/qemu_acceptance.py` | Четыре обязательных маркера и четыре поля JSON | +9 / −1 строк; 6 713 строк |
| `docs/stages/KERNEL_STAGE_883.md` | Этот отчёт | 52 строки |
| `docs/reports/control-center/DEV-04-QI-INDEX-883.md` | История этапа в Control Center | 11 строк |
| `CHANGELOG.md` | Результат этапа и snapshot | +6 / −0 строк; 5 817 строк всего |
| `docs/roadmap/KERNEL_CHECKLIST.md` | Этап 883 PASS; DEV-04 открыт | +3 / −2 строки; 1 061 строка всего |
| `docs/roadmap/KERNEL_ROADMAP.md` | Текущая точка проекта | +3 / −1 строка; 301 строка всего |
| `TEMP/stage883-qindex/build/` | Целевая сборка, отчёты, UART и intermediates | 66 файлов; 42 149 065 байт всего |
| `TEMP/stage883-qindex/build/BOOTX64.EFI` | EFI образ | 1 708 032 байта; SHA-256 `5395de2e2f08d6d0639cd67fa54e735e8332763a87f1f3425c4878a4be4c65d8` |
| `TEMP/stage883-qindex/build/guseva-p0.img` | Образ, принятый QEMU | 17 825 792 байта; SHA-256 `753cb3aa6557e600a1298eb9b7649e5742c6bdeee28f062cdd51b15276d836d2` |
| `TEMP/stage883-qindex/build/build-report.json` | Fingerprint сборки | 243 строки; 29 744 байта; SHA-256 `d407cbf0f5c23a39f3c3d38f2949fa11bdb686d759ed0ac0651333fa2257a4fe` |
| `TEMP/stage883-qindex/build/platform-report.json` | Структурированные результаты QEMU acceptance | 183 строки; 6 949 байт; SHA-256 `924edf0dbd056f1c83aee2c869f6fb4ff16b1f27b12461dca5af77dd6ded2c3f` |
| `TEMP/stage883-qindex/build/iommu-discovery-intel-boot.log` | UART гостевого запуска | 522 строки; 25 748 байт; SHA-256 `2ef7e83c9bbd52bbb008902006097b95123cf172f17bd9ee137ae7ee2aeb3640` |
| `TEMP/stage883-qindex/build/e1000-tx.pcap` | Захват Ethernet кадра | 2 строки; 100 байт; SHA-256 `f711089f989c5bb7c69d78a9f10ea741e11b5d582276b1d6c1e040ae6c1e89f4` |
| `work/stage883-qemu-r3.log` | Финальная QEMU приёмка | 992 строки; 56 699 байт; PASS |
| `work/stage883-qemu-r2.log` | Отказ stale fingerprint до старта QEMU | 9 строк; 608 байт |
| `work/stage883-build-r2.log` | Пересборка после изменения acceptance-скрипта | 243 строки; 29 987 байт |
| `work/stage883-office-prebackup.log` | Подтверждение отправки snapshot | 1 422 строки; 196 413 байт |

