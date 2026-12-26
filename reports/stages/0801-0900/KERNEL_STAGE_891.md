# Этап 891 — DEV-04: E1000 IPv4/UDP ingress в отдельный CPL3 listener

**Дата:** 30 ноября 2026 года  
**Статус:** PASS, целевой Intel q35/TCG QEMU. Карточка DEV-04-673 и UI-09 остаются частично реализованными.  
**Предэтапный backup:** Office Git snapshot `04b250be610b4695edb04be16e97392a48f10a36` (`891 — E1000 RX IPv4 UDP в CPL3 listener`).

## Цель

Проверить не только получение E1000 RX descriptor и выдачу кадра драйверу через syscall 90 (этап 889), но и реальную передачу поддерживаемого IPv4/UDP пакета отдельному CPL3-получателю через UDP listener syscall 84.

## Сквозной маршрут и результат

1. Host acceptance через QEMU filter-dump подал Ethernet IPv4/UDP пакет на E1000 в профиле Intel VT-d.
2. Гостевой E1000 CPL3-драйвер принял RX descriptor через owner-bound DMA ring и передал кадр ядру syscall 90.
3. Ядро разобрало IPv4/UDP и сопоставило пакет с endpoint UDP/7401, зарегистрированным компонентом-получателем `65539`.
4. Отдельный CPL3 listener прочитал пакет syscall 84 и проверил sequence `1`, source `10.2.2.10:49152`, destination `10.2.2.15:7401`, payload length `13` и test marker `4123117297643771207`.
5. Listener закрыл endpoint syscall 83. Только после проверки доставки и закрытия ядро выдало `NET-891PASS`.
6. E1000 завершил ограниченный RX teardown; owner-bound DMA reaper выполнил verified-stop, QI WAIT и освободил pin/domain.

Журнал QEMU подтверждает последовательность `syscall 84 delivered bytes=13` → проверка метаданных и payload → `NET-891PASS` → RX ring shutdown/cleanup. Счётчик назначения `7401` подтверждается записью endpoint регистрации и его разрешённым совпадением; поле destination port не является отдельным полем ABI syscall 84.

## Приёмка

```powershell
python tools/host/build.py --out TEMP/stage891-e1000-rx-ipv4-udp --platform-case network-pci-lease --iommu-test vtd-dma-edu-owner-pin-finalize
python tools/host/qemu_acceptance.py --build TEMP/stage891-e1000-rx-ipv4-udp --iommu-profile intel --timeout 90
```

| Проверка | Результат |
|---|---|
| EFI build | PASS; EFI 1,736,192 байта; disk image 17,825,792 байта |
| QEMU host acceptance | PASS, exit code 0; QEMU 11.1, q35/TCG, 128 MiB, 1 vCPU, Intel VT-d, E1000 |
| RX DMA и syscall 90 | PASS; RX descriptor/frame дошёл до драйвера CPL3 |
| IPv4/UDP ядра и endpoint | PASS; пакет сопоставлен listener UDP/7401 |
| CPL3 syscall 84 | PASS; отдельный component `65539` получил 13 байт и проверил метаданные/payload |
| Закрытие и DMA cleanup | PASS; syscall 83 закрыл endpoint; verified-stop/QI WAIT и pin/domain cleanup прошли |
| Faults | 0 в гостевом отчёте |
| EFI SHA-256 | `42d6ced19bde7fa2669488e6fbcf871a8f4aa911876e21e6cfac8b30ed0d320a` |
| Трасса | `TEMP/stage891-e1000-rx-ipv4-udp/boot.log`; platform report `TEMP/stage891-e1000-rx-ipv4-udp/platform-report.json` |

## Граница результата

Это сквозной гостевой IPv4/UDP ingress в QEMU, а не физический LAN тест. Проверка относится к одному vCPU и целевому профилю; полная K8-регрессия после изменения не запускалась. Физический NIC/VT-d, SMP, общий устойчивый сетевой сервис и закрытие родительских DEV-04/UI-09 критериев не заявляются. Следующий шаг — расширить матрицу UDP ingress/отказов и затем выполнить согласованную контрольную регрессию.

## Файлы, затронутые этапом

| Файл | Назначение |
|---|---|
| `src/drivers/platform_network_mmio.gsl` | CPL3 E1000 RX и UDP listener test-компоненты; 261 строка в текущем файле |
| `src/kernel/core/platform_runtime.gsl` | RX ring, IPv4/UDP ingress и runtime-переходы ядра; 6 308 строк |
| `src/kernel/core/platform_acceptance.gsl` | Гостевая приёмка E1000/UDP и lifecycle; 2 729 строк |
| `tools/host/qemu_acceptance.py` | Host-side injection, сопоставление trace и строгие pass markers; 6 777 строк |
| `docs/stages/KERNEL_STAGE_891.md` | Отчёт этапа; 46 строк |
| `docs/reports/control-center/DEV-04-E1000-UDP-RX-891.md` | История выполнения для Control Center; 10 строк |
| `docs/roadmap/KERNEL_CHECKLIST.md` | Ссылка на выполненный этап и уточнение UI-09; 992 строки |
| `docs/roadmap/KERNEL_ROADMAP.md` | Текущая точка проекта и оставшиеся границы; 218 строк |
| `CHANGELOG.md` | Запись результата; 3 994 строки |

Строки указаны для файлов целиком после этапа; это не число строк изменённого diff.

Pre-stage snapshot `04b250be610b4695edb04be16e97392a48f10a36` содержит состояние до этого этапа. По политике резервирования следующий snapshot будет создан непосредственно перед началом следующего этапа.
