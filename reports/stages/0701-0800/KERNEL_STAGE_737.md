# Этап 737 — UI-09: отдельное полномочие сетевого драйвера

**Дата:** 27 ноября 2026 года  
**Статус:** изменение контракта реализовано; нативные проверки и EFI-сборка PASS; аппаратная приёмка не выполнялась.

## Задача

Разделить доступ обычных приложений к UDP и полномочия CPL3 NIC-драйвера. До этапа syscalls 86 и 88–90 проверяли то же `network_udp`, что и прикладные endpoints. Это позволяло обычному сетевому приложению обращаться к интерфейсному ingress/driver ABI, если оно получало handle/lease.

## Изменения

- Добавлено отдельное доверенное полномочие `network_driver` с битом 4096 в host policy encoder.
- Маски компонентных манифестов и runtime activation расширены до 8191; syscall authorization принимает отдельный бит 4096.
- Syscall 86 (публикация профиля), 88 (просмотр TX кадра), 89 (подтверждение TX) и 90 (приём кадра) требуют `network_driver`.
- Syscalls 82–85 и 87 по-прежнему требуют `network_udp`. Право драйвера не включает UDP API, а право UDP-приложения не включает управление NIC-потоком.
- Сохранены проверки владельца профиля и активной generation-qualified I/O/MMIO lease. Право само по себе не выдаёт аппаратный device handle.
- ABI, архитектурный реестр и UI-09 checklist синхронизированы.

## Проверки

- `python -m unittest tests.kernel.test_network_parser -q` — **69/69 PASS**.
- `python -m unittest tests.kernel.test_components -q` — **9/9 PASS**, включая policy encoding и native GSL component registry.
- EFI build — **PASS**, 9 компонентов; `boot_test=not run by build.py`.
- EFI: 2 071 040 байт, SHA-256 `2f7b207cde0488d6839c348cb7470f8b97003d9288303e4b80719e0715dc9829`.
- Диск: 17 825 792 байта, SHA-256 `d1cf480632f0117e205006bb8967082d7f1850e9c1ff951409ab977c0523f98c`.
- Негативно проверено: `network_udp` не публикует NIC-профиль и не вызывает RX/TX driver syscall; `network_driver` не открывает UDP endpoint. Положительный драйверский RX/TX сценарий и приложение UDP send/receive сохраняют работу.
- QEMU NIC, PCI BAR/IRQ привязка, production DMA/IOVA, LAN и тестовый ПК не проверялись.

## Границы и следующий шаг

UI-09 остаётся частично реализованным. Отдельное право убирает смешение ролей, но не связывает профиль с PCI class/BDF и не удостоверяет заявленный MAC. Следующий архитектурный шаг — проверить и закрепить kernel device lease к конкретному обнаруженному PCI network function, не включая bus mastering или DMA до завершения DEV-04.

**Предэтапный Office snapshot:** `56c110e595059999ab83cb94096ad89845512fb0` (`737 — UI-09 dedicated network-driver authority`).

## Изменённые файлы

Полный перечень файлов, добавленных/изменённых строк и строк отчёта этапа приведён в карточке Control Center (материал в рабочем архиве).
