# Этап 552 — SAFE-05: native проверки отказов syscall 49

**Статус:** адресный Windows native профиль PASS. SAFE-05 остаётся открытым.

## Зачем нужен этап

Syscall 49 принимает CPL3-описатель поверхности и диапазон пикселей, а затем пишет изображение в framebuffer. Отказ на неверной геометрии или недоступной поздней PTE не должен менять экран.

## Выбранная проверка и архитектурные связи

Native harness вызывает настоящий GSL `p_syscall(49)` с полномочием `display_output`, двумя отображёнными страницами владельца и контрольным framebuffer. Он проверяет отказные пути dispatcher. Успешное чтение пикселей по гостевому виртуальному адресу выполняется в QEMU: host-native harness не создаёт такое отображение VA в адресном пространстве DLL, поэтому этот сценарий нельзя считать достоверным native-тестом. Полный гостевой путь уже проверен этапом 527.

Проверка диапазона до рендеринга связана с User PTE, владением кадрами, `display_output` и атомарностью framebuffer. Если проверять страницы по мере рисования, ошибка на поздней странице может оставить частично обновлённый экран.

## Результат

- Пять ошибочных описателей (нулевая ширина, нулевая высота, шаг меньше ширины, неизвестный формат, ширина выше лимита) вернули `IPC_BAD_MESSAGE`.
- Валидный описатель с отсутствующей второй PTE пиксельного диапазона вернул `IPC_BAD_POINTER`.
- Во всех шести отказах framebuffer совпал с исходным побайтно.
- Проверка полномочия `display_output` выполнена для вызывающего компонента.

## Проверка и границы

- `python -X utf8 -m py_compile tests/kernel/test_platform.py` — PASS.
- `$env:GUSEVA_PLATFORM_SURFACE_ONLY='1'; python -X utf8 -m unittest tests.kernel.test_platform.PlatformTests.test_common_objects_and_devices -v` — PASS, native Windows / Clang / rust-lld, шесть отказов.
- `python -X utf8 -m unittest tests.kernel.test_platform.PlatformTests.test_common_objects_and_devices -v` — PASS, штатный platform профиль: 1/3/7/32 компонентов, 1500 IPC exchanges, ownership/bounds/limits/device/IRQ сценарии.
- QEMU на этом этапе повторно не запускался. Успешная поверхность подтверждена отдельным гостевым этапом 527; этап 552 не подтверждает SMP, гонки PTE, K8-регрессию или полный SAFE-05.

Предэтапный Office Git backup: `1746a18139512c60f897a5269a3122f579e535e8` (`552 — SAFE-05 native syscall 49 dispatcher refusals`).

## Изменённые файлы

См. таблицу строк в конце отчёта Control Center: SAFE-05-SYSCALL49-NATIVE-DISPATCH-552 (материал в рабочем архиве).
