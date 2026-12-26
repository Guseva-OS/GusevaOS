# Этап 575 — SAFE-05: RO/NX поверхность syscall 49 через две PTE

**Дата:** 22 ноября 2026 года  
**Статус:** PASS в native-профиле полного GSL dispatcher; SAFE-05 остаётся открытым.

## Цель

Этап 574 доказал чтение одной динамической страницы `User/RO/NX` полным syscall 49. Оставалось проверить поверхность, начинающуюся на последних четырёх байтах PTE 264 и продолжающуюся через PTE 265, и отказ, если вторая страница исчезает.

## Результат

- Новый отдельный native профиль создаёт согласованные PTE, mapping и reverse-map для динамических страниц 264–265.
- Полный `p_syscall(49)` прочитал два `u32` пикселя с адреса `0x800108ffc`; по четыре байта пришлись на каждую страницу. Обе реальные host-страницы были `PAGE_READONLY`, обе PTE — `Present+User+NX` без RW.
- Оба пикселя появились во framebuffer, syscall вернул `0`.
- Затем PTE 265 была снята. Повтор syscall вернул `IPC_BAD_POINTER`; framebuffer остался побайтно неизменным после успешного кадра, PTE 264 не изменилась.
- После восстановления fixture-пути прошли этап 574 (RO single-PTE positive) и dynamic отказной профиль (5 отказов, включая cross-PTE hole).

## Проверки и границы

- `GUSEVA_PLATFORM_SURFACE_CROSS_PTE_READONLY_ONLY=1 python -X utf8 -m unittest tests.kernel.test_platform.PlatformTests.test_common_objects_and_devices -v` — PASS, полный native dispatcher.
- `GUSEVA_PLATFORM_SURFACE_READONLY_ONLY=1 ...` — PASS, один RO/NX источник.
- `GUSEVA_PLATFORM_SURFACE_DYNAMIC_ONLY=1 ...` — PASS, пять отказов и отсутствие частичной записи.
- `python -X utf8 -m py_compile tests/kernel/test_platform.py` — PASS.
- QEMU и загрузочный образ не запускались. Проверены native dispatcher, две страницы и atomic refusal; гостевой cross-PTE RO-путь, PTE race, повторный вход, SMP и полная K8-регрессия остаются непроверенными. SAFE-05 не закрыт.

## Архитектурный смысл

1. **Проблема.** Поверхность может пересекать PTE, а право чтения и ownership должны быть доказаны для каждой страницы до первого пиксельного вывода.
2. **Выбор.** Resolver проходит полный диапазон и сверяет PTE, reverse map и физические кадры; syscall рисует только после успешной проверки всех страниц. Read-only User/NX источник допустим.
3. **Связи.** Syscall 49, `display_output`, descriptor copy-in, геометрия, dynamic page map/reverse map, PTE User/NX и framebuffer.
4. **Если убрать или изменить.** Проверка только первой страницы может позволить частичный кадр перед отказом на второй; требование RW ошибочно исключит корректный immutable источник.

## Резерв и файлы

Предэтапный Office Git snapshot: `911f41672ec5038495c5c9aa569df35052dbeb1c` (`575 SAFE-05 syscall49 RO/NX pixel range crossing dynamic PTE`).

Ведомость файлов и количества строк находится в отчёте Control Center (материал в рабочем архиве).
