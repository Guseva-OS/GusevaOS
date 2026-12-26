# Этап 157 — SAFE-04: copy-out метрик планировщика через границу страниц

Дата: 11 ноября 2026 года  
Статус: адресный native-критерий syscall 61 принят.

## Результат

Расширен профиль с полномочием `manage_scheduling` для syscall 61:

- При writable User/NX первой странице и read-only User/NX второй странице 32-байтовый выходной диапазон, пересекающий границу страниц, возвращает `IPC_BAD_POINTER`.
- Все байты назначения, включая первые 16 байт на writable-странице и защитный хвост, остаются без изменений: ядро проверяет полный диапазон до copy-out.
- После изменения второй PTE на writable User/NX syscall успешно выдаёт метрики двух потоков `(123, 7, 45, 3)` через границу, не меняя защитный хвост.
- Прежние одностраничные read-only-отказ и writable-успех также прошли в том же профиле.

Команда:

```powershell
$env:GUSEVA_PLATFORM_TEST_COUNTS='1'
$env:GUSEVA_PLATFORM_TEST_SAFE04_SCHEDULER_METRICS_ONLY='1'
python -m unittest tests.kernel.test_platform.PlatformTests.test_common_objects_and_devices -v
```

Результат: 1 unittest PASS. Гостевой код не менялся; QEMU не запускался.

## Границы

Проверены syscall 61, вывод 32 байта, две смежные PTE в последовательной native PE-фикстуре и полномочие `manage_scheduling`. Гонки PTE, SMP, QEMU-инъекция и полный SAFE-04 не проверялись.
