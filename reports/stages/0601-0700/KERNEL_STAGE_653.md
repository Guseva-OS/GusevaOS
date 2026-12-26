# Этап 653 — DEV-03: идентификация PS/2-мыши и QEMU-приёмка

**Статус этапа:** целевой профиль supported принят по QEMU evidence. **DEV-03 остаётся открытым и частично реализованным.**

**Предэтапный Office Git snapshot:** `01824ec379367d762bae1ff7691e140f478104c8` (`653 — PS/2 мышь: обнаружение и QEMU-приёмка`).

## Результат

CPL3-драйвер `platform_mouse.gsl` отправляет PS/2 Identify `0xF2`, требует ACK `0xFA` и классифицирует ответ. ID `0x00` поддерживается текущим трёхбайтовым протоколом. Контроллер без ответа на Identify приводит к `MOUSE:DEVICE:ABSENT` и exit 7713; неподдерживаемый ID — к `MOUSE:DEVICE:UNSUPPORTED` и exit 7714. Поддерживаемое устройство отмечает `MOUSE:DEVICE:SUPPORTED`, настраивает поток и объявляет `MOUSE:READY`. В standalone-профиле IPC не вызывается без capability.

В стандартном профиле QEMU хост отправляет два события: движение с нажатием и обратное движение с отпусканием. Драйвер подтверждает оба IRQ, сохраняет два события и завершает компонент штатно.

## Проверки

| Проверка | Результат |
|---|---|
| `python tools/host/build.py --platform-case mouse --out TEMP/stage653-mouse-final` | PASS; актуальная сборка и fingerprint |
| `python tools/host/qemu_acceptance.py --build TEMP/stage653-mouse-final --timeout 45` | PASS, exit 0 |
| Профиль | QEMU 11.1, q35/TCG, 128 МиБ, 1 CPU |
| Устройство и ввод | `MOUSE:DEVICE:SUPPORTED` → READY → DONE; 2 события, IRQ/ACK 2/2 |
| Состояние мыши | x=640, y=400, buttons=0, queued=2, lost=0, packets=2 |
| Жизненный цикл | 1 компонент; 14 страниц возвращено; faults=0 |
| Очистка | live capabilities, IPC requests, device leases и object references = 0 |
| Защита памяти | W^X включён, User-доступ к kernel mappings отсутствует, private mapping проверен |
| Python host-проверки | `py_compile` для `platform_check.py`, `qemu_acceptance.py`, `build_impl.py` — PASS |

Образ: SHA-256 `4db198f0216ca9a7f717916d99ec160a2a103cdf9ff4abd170b53913db518a36`, 17 825 792 байта. EFI: SHA-256 `15233936f69a470f62553dd8141991a7efc7a57b6bed40d1622da5e5512237aa`, 1 328 640 байт. QEMU- и build-артефакты перечислены в инвентаре (материал в рабочем архиве).

## Исправленные причины отказов

- Драйвер standalone-профиля не выдавал READY до ожидания событий, в то время как host runner отправляет мышиный ввод после READY. READY теперь публикуется после настройки IRQ; служебный run_mode 12 сохраняет READY IPC-handshake.
- Общий обработчик пытался отправить IPC и в standalone-профиле, где нет send capability. IPC выполняется только в режимах, которым выданы соответствующие права.
- Восстановленный stage-299 host-checker содержал устаревшие нормы шести событий и неверные переходы проверки координат. Профильная проверка теперь ожидает два QMP-пакета и проверяет именно x=640/y=400, состояние кнопки, очередь, потери и ACK.

Сообщение `IOAPIC mask readback=1` не являлось блокировкой: целевой профиль после него успешно доставил события, подтвердил ACK и очистил lease.

## Границы результата

Гостем подтверждён только поддерживаемый ID `0x00`. Отдельные QEMU-пробы absent/unsupported при работающем i8042 не выполнялись, хотя обработчики исходов реализованы. Не подтверждены wheel IDs 03/04, USB/HID, физическое оборудование, полный перечень устройств и отказ/восстановление всех драйверов. DEV-03 поэтому остаётся незакрытым.

## Изменённые и созданные файлы

Строки и дельты ниже рассчитаны относительно предэтапного snapshot; выходные бинарные файлы перечислены в inventory по размеру.

| Файл | Назначение | Строк всего | Дельта +/− |
|---|---|---:|---:|
| `src/drivers/platform_mouse.gsl` | Identify мыши, классификация устройства, READY и ограничение IPC по профилю | 190 | +63/−16 |
| `src/kernel/core/platform_acceptance.gsl` | Норматив двух событий мышиного профиля | 1843 | +2/−2 |
| `tools/host/platform_check.py` | Профильные счётчики и исправление проверки координат | 4770 | +64/−7 |
| `tools/host/qemu_acceptance.py` | Двухпакетный ввод мыши для QEMU | 3959 | +28/−12 |
| `docs/roadmap/KERNEL_CHECKLIST.md` | Статус и остаток DEV-03 | 903 | +1/−1 |
| `docs/roadmap/KERNEL_ROADMAP.md` | Текущий результат этапа | 40 | +2/−0 |
| `CHANGELOG.md` | История результата, проверки и ограничения | 4221 | +9/−0 |
| `docs/stages/KERNEL_STAGE_653.md` | Отчёт этапа | 56 | +56/−0 |
| `docs/reports/control-center/DEV-03-PS2-MOUSE-ID-653.md` | История этапа в карточке Control Center | 24 | +24/−0 |
| `TEMP/stage653-mouse-artifact-inventory.md` | Состав build/QEMU output, строки и размеры | 81 | +81/−0 |
