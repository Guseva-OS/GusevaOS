# Этап 725 — ARP reply в kernel TX queue

**Дата:** 27 ноября 2026 года  
**Направление:** UI-09 — сетевая архитектура ядра  
**Статус:** native-проверки и EFI build PASS; NIC consumer не подключён.

## Результат

ARP reply, сформированный ingress для запроса к локальному IPv4, теперь помещается в kernel-owned bounded TX queue. Очередь находится через TX registry по паре `владелец интерфейса + поколенческий handle интерфейса`; входной код не принимает указатель очереди от приложения. Перед формированием и постановкой кадра проверяются registry, владелец/handle, очередь, её ёмкость и отсутствие пересечения с runtime, входным кадром, scratch и выходным буфером.

Успех возвращает токен очереди. Нет активной привязки — `IPC_STALE`; очередь заполнена — `IPC_FULL` без перезаписи старого кадра. Существующая UDP маршрутизация остаётся на прежней registry/queue ветке.

## Проверки

- `python -m unittest tests.kernel.test_network_parser -v` — PASS, 55/55.
- Проверены lookup по owner/interface, отказ при несовпавшем владельце, чтение через TX peek и подтверждение commit, полная очередь без перезаписи, сохранение UDP dispatch.
- `python tools/host/build.py` — PASS, 9 компонентов. EFI payload: 2 046 464 байта, SHA-256 `ae841661e7a47f7614a8e5dd991c2cebf28d07194c50d543e1ab15c2c106e564`; образ диска: 17 825 792 байта, SHA-256 `821f24312a3e637feee4c7f219a49cdee019d1e11b1fefee8c07000952fd9bde`.

## Ограничения

Это только kernel queueing. Нет NIC TX consumer, аппаратного завершения дескриптора, QEMU/NIC/LAN, IRQ или DMA проверки. Queue owner и interface handle поступают от kernel ingress call context; проверка реального device lease и BAR/IRQ identity ещё не выполнена. PCI Bus Master и DMA NIC не включались; DEV-04 остаётся обязательным допуском к аппаратному TX.

Предэтапный Office snapshot: `300d275a5327a5d12dd2f2f357c37394720878a`.

Подробный перечень файлов и артефактов приведён в отчёте Control Center (материал в рабочем архиве).
