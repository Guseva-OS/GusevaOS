# Этап 149 — SAFE-04: PTE-проверки масштабируемой поверхности

**Состояние:** адресный native-критерий syscall 33 принят; SAFE-04 остаётся в работе.

## Результат

- Syscall 33 (`scaled surface`) возвращает `IPC_BAD_POINTER` для незамаппированного входного буфера и для PTE без User-бита.
- В обоих отказных случаях 2080 байт ядрового scratch и весь framebuffer остаются неизменными.
- Read-only Present/User/NX PTE принимается как входная поверхность. Вызов успешно копирует и рисует масштабированный кадр; проверены ненулевой пиксель и изменение framebuffer.
- Один компонент, faults и остаточные ссылки — 0.
- Приёмка: `$env:GUSEVA_PLATFORM_TEST_COUNTS='1'; $env:GUSEVA_PLATFORM_TEST_SAFE04_SCALED_SURFACE_ONLY='1'; python tests/kernel/test_platform.py PlatformTests.test_common_objects_and_devices -v` — 1 unittest PASS.

## Границы

Проверен нативный путь syscall 33 с поверхностью 32×16, масштабом 2 и framebuffer 320×200. Гостевой код не менялся; QEMU-инъекция для syscall 33, смена PTE во время копирования, SMP и полный SAFE-04 не проверены.
