# Этап 697 — UI-09: безопасное обнаружение сетевого PCI-контроллера

**Статус:** GSL-код собран; гостевой запуск не выполнялся. UI-09 остаётся частичным.

## Результат

В `src/kernel/core/platform_dma.gsl` ранний проход PCI, который отключает Bus Master, теперь распознаёт функции класса Network Controller (`0x02`). Для такой функции выводятся шина, устройство, функция, подкласс, vendor ID и device ID. Информация печатается только если Bus Master изначально был выключен либо его отключение подтверждено чтением регистра обратно. При ошибке отключения запись не выводится как безопасно обнаруженная.

Это безопасный начальный шаг сетевой поддержки: он позволит узнать модель NIC на отдельном тестовом компьютере до написания драйвера. Сетевой драйвер, BAR/MMIO доступ, IRQ lease, DMA buffers/IOVA, Ethernet RX/TX, IPv4/UDP и удалённое управление не реализованы.

## Сборка

- Команда: `python tools/host/build.py --out TEMP/stage697-net-discovery`.
- Результат сборки: `success`; платформа `рабочий-стол`; 9 компонентов.
- EFI: 1 980 416 байт; SHA-256 `2eca8afa4e6365aaa8570bd060b28474fade4bc3a89d8d63cccd7698c85fa592`.
- Образ: SHA-256 `f6f4b1881cc9b27677f7d2d1237cddbf38c1e9b908b265cf96c9b75a281c0615`.
- `boot_test=not run by build.py`; QEMU и физический тестовый ПК не запускались.

## Ограничения и следующий шаг

На момент работы буква `E:` не была подключена в текущем сеансе Windows, поэтому USB не обновлялась. Свежая сборка сохранена в `TEMP/stage697-net-discovery`. После подключения USB этот EFI можно перенести туда и загрузить на отдельном тестовом ПК, затем прислать журнал `PCI-NET` с BDF/vendor/device. По ID выбирается конкретный NIC для GSL-драйвера. Перед RX/TX сначала требуется завершить production DMA buffers/IOVA и подтвердить DEV-04; включать Bus Master до этого нельзя.

## Файлы этапа

- `src/kernel/core/platform_dma.gsl` — GSL-код обнаружения NIC; 490 строк всего, относительно снимка +23/−0.
- `docs/architecture/PLATFORM_DEVICE_INVENTORY.md` — границы PCI/NIC; 36 строк, +3/−1 (общее число включает более ранние изменения из снимка).
- `docs/roadmap/KERNEL_CHECKLIST.md` — статус UI-09 и ссылка; 909 строк, +1/−1.
- `docs/roadmap/KERNEL_ROADMAP.md` — результат и ограничения; 118 строк, +3/−1.
- `CHANGELOG.md` — запись этапа; 4445 строк, +5/−0.
- `docs/stages/KERNEL_STAGE_697.md` — этот отчёт этапа; 35 строк.
- `docs/reports/control-center/UI-09-NETWORK-PCI-DISCOVERY-697.md` — отчёт CRM; 9 строк.
- `work/control-center/UI-09-NETWORK-task.json` — активная карточка; 10 строк. `work/control-center/UI-09-NETWORK-stage.json` — запись результата; 6 строк.
- `TEMP/stage697-net-discovery/BOOTX64.EFI` — EFI-образ, 1 980 416 байт; `esp/EFI/BOOT/BOOT.MAN` — манифест, 608 байт; `build-report.json` — отчёт сборки, 236 строк; остальное — промежуточные объекты сборки.

Предэтапный Office Git snapshot: `775e5bce6651328f8b474bd3857959d683ae6101`.
