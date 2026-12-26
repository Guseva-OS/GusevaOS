# Этап 732 — отдельный сетевой драйвер и приложения

**Дата:** 27 ноября 2026 года  
**Направление:** UI-09 — сетевая архитектура ядра  
**Статус:** driver/app ABI и сквозной нативный сценарий реализованы; QEMU NIC и физическая сеть не проверялись.

## Реализовано

- Драйвер владеет активной I/O/MMIO device lease и публикует профиль через syscall 86.
- Приложение с `network_udp` получает opaque interface handle syscall 87; устройство остаётся владельцу-драйверу.
- Syscall 85 находит профиль и TX queue по владельцу-драйверу, поэтому сетевое приложение может отправить UDP без device lease.
- Interface handles уникальны в registry. Освобождение lease снимает профиль и инвалидирует опубликованный handle.

## Проверки

- `python -m unittest tests.kernel.test_network_parser -v` — **67/67 PASS**, 15,573 с.
- Два отдельных CPL3-компонента прошли публикацию профиля, получение handle приложением, отказ при неверном payload, ARP retry и маршрутизацию в TX queue драйвера. После отзыва device lease приложение получает `IPC_STALE`.
- EFI build success, 9 компонентов; EFI 2,065,920 байт SHA-256 `6f0b3d38a13441a7a313f4b811cfbf21b5bd4749c02bd269741d993b7dd6d748`.
- Дисковый образ 17,825,792 байт SHA-256 `baeb27e4e613d2ba39b494b1ea7db68dd64d2a1ee4e0b3aee51dfa801a4fd905`.
- NIC TX/RX consumer, QEMU, DMA/IRQ, LAN и отдельный тестовый компьютер остаются открытыми.

Предэтапный Office snapshot: `4d9f7a3aeb2b2a00061faed76b56334eadbdc794`. UI-09 не закрыт.
