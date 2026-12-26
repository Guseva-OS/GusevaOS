# Этап 574 — SAFE-05: syscall 49 читает RO/NX поверхность

**Дата:** 22 ноября 2026 года  
**Статус:** PASS в native-профиле GSL dispatcher; SAFE-05 остаётся открытым.

## Цель

Syscall 49 считывает пиксели из пользовательской поверхности, но resolver требовал PTE `Present+RW+User+NX`. Право записи для источника чтения не нужно. Этап проверяет и разрешает read-only поверхность, сохраняя требования принадлежности кадра, User и NX.

## Изменение и результат

- `диспетчер_страницы_поверхности_проверить` принимает права PTE `Present+User` (`5`, RO) или `Present+RW+User` (`7`), требует NX и совпадение физического кадра с mapping/reverse map.
- Native harness резервирует VA `0x800108000`, заполняет два RGB-пикселя, переводит хост-страницу в `PAGE_READONLY`, устанавливает guest PTE `User/RO/NX` и вызывает настоящий `p_syscall(49)`.
- Syscall вернул `0`, оба значения появились во framebuffer; защита хост-страницы и PTE после вызова не изменились.
- Повторно прошли dynamic refusal-профиль: пять отказов, включая supervisor, executable, missing PTE, неверный кадр и PTE-hole; framebuffer не меняется.
- Повторно прошёл статический refusal-профиль: malformed descriptor и missing second PTE отказали без изменения framebuffer.

## Проверки и границы

- `GUSEVA_PLATFORM_SURFACE_READONLY_ONLY=1 python -X utf8 -m unittest tests.kernel.test_platform.PlatformTests.test_common_objects_and_devices -v` — PASS, полный native GSL dispatcher, два пикселя из `PAGE_READONLY`.
- `GUSEVA_PLATFORM_SURFACE_DYNAMIC_ONLY=1 ...` — PASS, пять атомарных отказов и принятие RO/User/NX resolver-ом.
- `GUSEVA_PLATFORM_SURFACE_ONLY=1 ...` — PASS, пять отказов static-профиля.
- QEMU и загрузочный образ не запускались. Проверка native, не доказывает гостевой RO-путь, конкурентный отзыв PTE, повторный вход или SMP; SAFE-05 не закрыт.
- Первоначальный тестовый запуск обнаружил требование Windows `VirtualAlloc` к 64-КБ выравниванию резерва; фикстура исправлена и все три профиля повторно прошли.

## Архитектурный смысл

1. **Проблема.** Для чтения пикселей ядру не нужно право записи в пользовательскую страницу. Лишнее требование RW отвергает корректные immutable/RO буферы и смешивает copy-in с copy-out политикой.
2. **Выбор.** Требовать `Present+User+NX`, проверять владельца физического кадра и принимать как RO, так и RW источник. NX сохраняет запрет на executable surface; запись ядра направлена во framebuffer, а не в CPL3.
3. **Связи.** Syscall 49, dynamic page/reverse maps, PTE, полномочие `display_output`, проверка геометрии и целого диапазона, framebuffer backend.
4. **Если убрать или изменить.** Возврат обязательного RW без необходимости ломает read-only callers. Удаление User/NX/frame ownership checks допускает чтение чужого или исполняемого отображения.

## Резерв и файлы

Предэтапный Office Git snapshot: `b5bd3406324715faeffbb2f46e4b28237ff034fa` (`574 SAFE-05 syscall49 accept readonly NX source surface`).

См. ведомость актуальных файлов и числа строк в отчёте Control Center (материал в рабочем архиве).
