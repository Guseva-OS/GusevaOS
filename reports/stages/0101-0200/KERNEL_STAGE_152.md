# Этап 152 — SAFE-04: PTE-проверки прямого вывода поверхности

**Состояние:** адресный native-критерий syscall 32 принят; SAFE-04 остаётся в работе.

## Результат

- Syscall 32 отклоняет незамаппированный и Present/Supervisor-only 2080-байтовые буферы как `IPC_BAD_POINTER`; scratch ядра и framebuffer остаются неизменными.
- Буфер с Present/User/NX без Writable принимается как вход: кадр успешно выводится в framebuffer, контрольный пиксель изменён.
- Проверка выполняется в том же целевом сценарии, что и syscall 33; для syscall 33 сохранены проверки незамаппированного/supervisor отказа, атомарности и успешного read-only User/NX ввода.
- Команда: `$env:GUSEVA_PLATFORM_TEST_COUNTS='1'; $env:GUSEVA_PLATFORM_TEST_SAFE04_SCALED_SURFACE_ONLY='1'; python -m unittest tests.kernel.test_platform.PlatformTests.test_common_objects_and_devices -v` — 1 unittest PASS.

## Границы

Проверены syscall 32/33 с одним буфером поверхности 32×16, framebuffer 320×200, один компонент и последовательная native PE-фикстура. QEMU-инъекция, PTE-гонка, SMP и полный SAFE-04 не проверялись.
