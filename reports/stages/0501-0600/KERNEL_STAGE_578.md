# Этап 578 — SAFE-05: syscall 49 читает гостевую User/RO/NX поверхность

**Статус:** PASS в целевой CPL3/QEMU-проверке; SAFE-05 остаётся открытым.

## Задача

Подтвердить в гостевой системе разрешённый путь syscall 49 с источником пикселей в User/RO/NX-странице. Ранее позитивное чтение RO/NX проверялось native, а гостевой профиль проверял RW/NX и отказ RO+X.

## Изменения

- В `platform_acceptance.gsl` добавлена подготовка страницы только в тестовом профиле `surface`: динамическая страница компонента заполняется до старта CPL3, затем PTE сверяется с точным значением `Present+User+RO+NX`. Нового syscall и изменения обычного выделителя нет.
- `platform_surface.gsl` передаёт отдельную RO/NX-страницу в syscall 49 и проверяет результат.
- Host-приёмка проверяет syscall result/marker и оба пикселя по QEMU screenshot.

## Приёмка

- Сборка: `python -X utf8 tools/host/build.py --out TEMP/stage578-safe05-ro-nx --platform-case surface` — PASS.
- QEMU: `python -X utf8 tests/kernel/test_boot.py --build TEMP/stage578-safe05-ro-nx --timeout 180` — PASS, QEMU 11.1.0, q35/TCG, 128 МиБ, 1 CPU.
- CPL3 syscall 49 успешно прочитал источник с PTE `Present+User+RO+NX`; оба пикселя `(900,300)` и `(901,300)` совпали с ожидаемым цветом кадра.
- Сохранены прежние проверки RW/NX, RO+X отказа, PTE-hole atomicity, descriptor cross-PTE, формата и геометрии.
- CPL3 faults: 0. Возвращено 29 страниц; общий счётчик возврата совпал с журналом компонента. Остаточные capabilities, IPC requests, device leases и object references: 0.
- SHA-256 образа: `c357deb8a45ca7966090f19c5f4d7e8ae1cd4d2e61f82d22784e403870c80f5f`.

## Границы результата

Проверен один компонент на одном CPU. Этап не доказывает конкурентное изменение PTE, SMP, полную K8-регрессию или закрытие SAFE-05.

## Резервная точка и артефакты

Предэтапный Office Git snapshot: `67be6b5f6140b741cd717a139782f7dd904d4286` (`578 SAFE-05 syscall49 guest RO NX source`). Сборка, boot/platform отчёты, снимок экрана и журналы находятся в `TEMP/stage578-safe05-ro-nx/`. Реестр размеров и строк: манифест этапа (материал в рабочем архиве).

Отчёт для карточки Control Center: SAFE-05 syscall49 RO/NX guest (материал в рабочем архиве).
