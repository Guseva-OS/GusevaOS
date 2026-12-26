# Этап 945 — SAFE-09: ограниченное восстановление ATA после timeout

**Статус: PASS в QEMU UP для ограниченного профиля. SAFE-09 остаётся открыт.**

## Результат

После принятой ATA READ-команды драйвер достиг bounded DRQ polling timeout: 10 000 опросов, исходный ATA status `208` (`0xD0`, BSY=1, DRQ=0), ошибка драйвера `13`. Затем он выполнил ATA software reset (SRST): assert, ожидание одного PIT tick, release и bounded опрос alternate status. Все три syscall результата равны 0; после reset канал сообщил status `80` (`0x50`) на первом опросе — BSY/DRQ/ERR/DF отсутствуют. Исходная ошибка timeout сохранена и передана по CPL3 driver → block service → client: driver `4`, service `10`, client `FAILED/status=6/count=0`; клиентский буфер не изменён.

## QEMU приёмка

Свежая сборка и QEMU 11.1.0, q35/TCG, UEFI, 128 MiB, один CPU: PASS; тот же образ повторно принят runner-ом, результат и итоговый QMP-счётчик совпали. Image SHA-256: `1af4f4265bfd847ae266194ab2a9824876df0938a2b4ee8987f06f87c9e5f32d`. Гостевые маркеры `BLK_ROUTE_ATA_RECOVERY_PASS` и `BLK_ROUTE_ATA_TIMEOUT_PASS`; ядро штатно остановилось. Запущены 3 CPL3-компонента, faults=0, освобождено 59 страниц.

QMP зафиксировал на момент гостевого timeout: 0 успешных и ошибочных завершённых reads. После SRST к итоговой статистике добавилась одна неуспешная backend read operation; успешных read bytes и writes — 0. Fixture SHA-256 до/после одинаков: `4a6104adfcb0a033a312775179b2e5d8a8d599a3c1acf4e1e6cabdfcc370594f`. Это наблюдение QEMU backend после SRST; оно **не доказывает остановку физического ATA-устройства или гарантированную отмену уже выданной команды**.

Артефакты сборки/гостевого запуска: `TEMP/stage945-ata-recovery-qemu/` (материал в рабочем архиве), включая `build-report.json`, `boot-report.json`, `boot.log`, `qemu.stdout.txt` и образ.

## Воспроизведение

```powershell
python tools/host/build.py --out TEMP/stage945-ata-recovery-qemu --platform-case blk-route --blk-request-count 1 --blk-request-lba 2 --blk-expect-reject --blk-ata-timeout-test
python tools/host/qemu_acceptance.py --build TEMP/stage945-ata-recovery-qemu --timeout 20
```

## Границы

Это один UP/QEMU acceptance-профиль с задержанным backend чтения. Он подтверждает последовательность SRST и idle status в данной модели QEMU, передачу исходного отказа и очистку гостевых ресурсов. Он не подтверждает физический ATA/SATA диск, отмену уже принятой команды на аппаратуре, wall-clock timeout, запись/FLUSH, файловую систему или полную K8-регрессию. Следующий BLK-этап не начинался в рамках этой приёмки.

Предэтапный Office snapshot: `31b12fb6d878b69ff92f6ee55364fac3d6b35936`. Во время вызова справки инструмента резервирования ранее была создана дополнительная точка с меткой `--help`: `3f8901c5d7497440d05d5d933f6bd245f3355251`; она не заменяет предэтапный snapshot 945 и не удалялась.

## Файлы и изменения

Изменённые исходники (числа добавленных/удалённых строк относительно предэтапного snapshot):

| Файл | Строк добавлено / удалено | Строк всего после этапа |
|---|---:|---:|
| `src/drivers/platform_device.gsl` | +31 / −1 | 1 417 |
| `src/kernel/core/platform_acceptance.gsl` | +2 / −2 | 2 823 |
| `tools/host/platform_check.py` | +18 / −1 | 5 738 |
| `tools/host/qemu_acceptance.py` | +20 / −4 | 7 313 |

Созданы отдельные отчёты этапа и Control Center. В отчёте Control Center зафиксированы созданные файлы и число строк; исходные дельты сверены с предэтапным Office snapshot.