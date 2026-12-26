# Этап 662 — DEV-03: отсутствующая PS/2-мышь при работающем i8042

**Статус:** PASS в узкой границе синтетического CPL3/QEMU-транспорта. DEV-03 остаётся частичным.

## Цель

Проверить production-путь обнаружения мыши, когда контроллер i8042 проходит самотест, но отдельная PS/2-мышь не отвечает на команду Identify. Отказ устройства должен завершаться ограниченным ожиданием, без сбоя CPL3-компонента и без утечки ресурсов.

## Изменение

- Действия ожидания i8042, самотеста контроллера, отправки команды и Identify вынесены в общий `platform_mouse_protocol.gsl`.
- Production-драйвер `platform_mouse.gsl` и синтетический CPL3/QEMU transport используют тот же общий протокол.
- Добавлен профиль `mouse-identify-transport`. Он подтверждает ответ `0x55` на самотест, отправляет команды `0xA8`, `0xD4`, `0xF2`, затем проверяет отсутствие ответа после ровно 10 000 опросов статуса.
- Профиль 76 зарегистрирован в маршрутизации guest acceptance. До этого маршрутизация не запускала нужный CPL3-пакет; первая проверка выявила это и завершилась ошибкой, затем профиль был исправлен и пересобран.

## Проверки и результат

Предэтапный снимок Office Git создан до изменений и отправлен в `office/backup/stage-snapshots`: `8344be95f110288bd5c254a2fe3e6b8ec37dfd8a`.

1. `python tools/host/build.py --out TEMP/stage662-mouse-absent --platform-case mouse-identify-transport` — сборка PASS.
2. `python tools/host/qemu_acceptance.py --build TEMP/stage662-mouse-absent --timeout 90` — PASS, QEMU 11.1, q35/TCG, UEFI, 128 МиБ, 1 CPU. i8042 self-test прошёл; мышь не ответила; Identify завершился безопасным отсутствием после 10 000 ограниченных опросов. CPL3: 1 компонент, 1 запуск, 14 страниц возвращено, faults=0, живых ресурсов нет. Образ SHA-256: `cb16e787e20ba3127dce3c9746b172c3f4d4b011c66a55a99a3b8be2481cb499`.
3. `python tools/host/build.py --out TEMP/stage662-mouse-standard --platform-case mouse` — сборка PASS после переноса production-протокола.
4. `python tools/host/qemu_acceptance.py --build TEMP/stage662-mouse-standard --timeout 90` — PASS, QEMU 11.1, q35/TCG, UEFI, 128 МиБ, 1 CPU. Получено 2 пакета мыши и 2 IRQ/ACK; координаты 640,400; потерь пакетов нет; faults=0; capabilities, requests, device leases и object references очищены. Образ SHA-256: `ded72d2715d1170afe094632d4fa0559ee0f7f0b5f049531f93a0daac49890f5`.

## Границы результата

Сценарий отсутствия устройства использует синтетический транспорт и подтверждает общую CPL3-логику протокола, но не эмулирует реальную отсутствующую мышь на физическом i8042. Не проверялись другие модели QEMU и физическое оборудование. Поэтому DEV-03 не закрывается.

## Изменённые файлы

Числа строк относительно предэтапного снимка `8344be95f110288bd5c254a2fe3e6b8ec37dfd8a`:

| Файл | Добавлено | Удалено | Назначение |
|---|---:|---:|---|
| `src/drivers/platform_mouse.gsl` | 0 | 57 | Удалены действия, перенесённые в общий протокол |
| `src/drivers/platform_mouse_protocol.gsl` | 58 | 0 | Общий production/test Identify-протокол |
| `src/drivers/platform_mouse_identify_transport.gsl` | 59 | 0 | Синтетический CPL3-транспорт отсутствующей мыши |
| `src/kernel/core/platform_acceptance.gsl` | 5 | 3 | Регистрация профиля 76, проверка результата и диагностика |
| `tests/kernel/test_boot.py` | 4 | 1 | Ожидаемый маркер и очистка экрана для нового профиля |
| `tools/host/build_impl.py` | 7 | 7 | Сборка, выбор источника и общий протокол для mouse-профилей |
| `tools/host/platform_check.py` | 49 | 0 | Проверка результатов и очистки ресурсов |
| `tools/host/qemu_acceptance.py` | 2 | 2 | Учет профиля в проверке IRQ/APIC-отображений |

Созданы также этот отчёт, отчёт Control Center и инвентарь артефактов в `TEMP/stage662-artifact-inventory.md`.

