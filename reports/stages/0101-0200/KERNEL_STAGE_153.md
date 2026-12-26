# Этап 153 — SAFE-04: PTE-проверки syscall 51

Дата: 11 ноября 2026 года  
Статус: целевой native-сценарий принят.

## Изменение и результат

В адресный профиль поверхности добавлены проверки syscall 51 — показа кадра по описателю и динамическому буферу пикселей:

- Незамаппированный и Present/Supervisor-only описатели возвращают `IPC_BAD_POINTER`; зарезервированная область scratch ядра не меняется.
- Read-only User/NX описатель допустим для copy-in.
- Незамаппированный и supervisor-only динамические буферы пикселей отклоняются до записи пикселей во framebuffer.
- Read-only User/NX поверхность принимается и отображается.
- Существующие проверки syscall 32 и 33 в этом же профиле также прошли.

Проверка:

```powershell
$env:GUSEVA_PLATFORM_TEST_COUNTS='1'
$env:GUSEVA_PLATFORM_TEST_SAFE04_SCALED_SURFACE_ONLY='1'
python -m unittest tests.kernel.test_platform.PlatformTests.test_common_objects_and_devices -v
```

Результат: 1 unittest PASS. Гостевой исходный код не менялся; QEMU не запускался.

## Границы

Проверен один компонент в последовательной native PE-фикстуре, один кадр поверхности и конкретные PTE-состояния. Это не проверяет конкурентную смену PTE, SMP, все размеры/границы syscall 51 или полный SAFE-04. SAFE-04 остаётся в работе.
