# Этап 889 — DEV-04: E1000 RX ring до CPL3 syscall 90

**Дата:** 30 ноября 2026 года  
**Статус:** PASS, целевой Intel q35/TCG QEMU. Родитель DEV-04 остаётся в работе.  
**Граница доказательства:** QEMU e1000e + Intel VT-d, один vCPU; это не физический NIC/IOMMU и не полная K8-регрессия.

## Предэтапный backup

До изменений создан Office Git snapshot `3c991da9a2a9534758346b87a2bb91ccefc44ef4` (`889-e1000-rx-ingress`).

## Что реализовано

- Syscall 86 публикует owner-bound IPv4-профиль для фактического BDF NIC. Убрана ошибочная зависимость admission профиля от уже созданной TX-очереди; перед TX syscall по-прежнему требует очередь.
- Syscall 97 ограниченно конфигурирует E1000 RX `RCTL/RDBAL/RDBAH/RDLEN/RDH/RDT`; базовый адрес кольца разрешается только по owner-bound DMA pin handle.
- CPL3-драйвер строит RX-кольцо из закреплённой страницы, принимает кадр в DMA-буфер, передаёт его через syscall 90 и выполняет teardown.
- Для `RDLEN=0` ядро требует readback `RCTL=0`; порядок очистки после останова RX проверяется до MMIO write.
- Host acceptance ждёт `NET-889: RX ring ready`, отправляет ограниченную серию Ethernet-кадров через QEMU socket backend и проверяет гостевой PASS до остановки ядра. Журналы TX и RX разделены по префиксам.

## Приёмка

Команды:

```powershell
python tools/host/build.py --out TEMP/stage889-e1000-rx-ingress --platform-case network-pci-lease --iommu-test vtd-dma-edu-owner-pin-finalize
python tools/host/qemu_acceptance.py --build TEMP/stage889-e1000-rx-ingress --iommu-profile intel --timeout 45
```

| Проверка | Результат |
|---|---|
| Целевая EFI сборка | PASS; EFI `1,722,880` байт, disk image `17,825,792` байт |
| Intel q35/TCG, 128 MiB, 1 CPU | PASS; host acceptance завершился кодом 0 |
| QEMU RX injection | 8 кадров по 60 байт отправлено после включения RCTL; гостевой descriptor завершился |
| RX descriptor / buffer | `DD|EOP = 3`, длина `60`, payload marker `4051059703605843271` |
| syscall 90 | Вызван с CPL3-буфером и длиной 60; `IPC_BAD_MESSAGE` ожидаем для тестового EtherType `0x88b5`, который не поддерживает ограниченный IPv4 parser |
| RX teardown | `RCTL=0`, очистка `RDBAL=0`, `RDLEN=0` — все readback/result `0`; затем owner-bound unpin и verified-stop reaper |
| TX в том же профиле | Два descriptor завершены (`DD=1` каждый); QEMU filter-dump захватил два 60-байтовых кадра |
| MMIO и жизненный цикл | UI-09-744/747 PASS; поддельный pin отклонён, границы/чужой владелец запрещены, DMA pin/domain освобождены reaper; faults=0 |
| Образ SHA-256 | `b6cbd148fcbb1b6e360084d1c6abbccbb2a0cfdf38c32ac553af032e6989b578` |

## Открытые границы

Этот этап подтверждает приём кадра до CPL3 и безопасный ограниченный teardown в QEMU. Он не подтверждает разбор поддерживаемого IPv4/UDP пакета, сетевой обмен с физическим ПК, физические NIC/VT-d, конкурентный DMA, SMP либо полную K8-регрессию после изменений этапа 889. DEV-04 не закрывается этим этапом.

## Артефакты и связанные записи

- QEMU JSON: `work/stage889-qemu-targeted-pass.json`.
- Сборка, UART, pcap, VT-d trace и снимки: `TEMP/stage889-e1000-rx-ingress/`.
- Отчёт Control Center: `../reports/control-center/DEV-04-E1000-RX-INGRESS-889.md`.
- Предэтапный snapshot: `3c991da9a2a9534758346b87a2bb91ccefc44ef4`.
