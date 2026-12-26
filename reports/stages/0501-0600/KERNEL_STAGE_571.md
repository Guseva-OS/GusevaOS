# Этап 571 — SAFE-05: динамический native PTE resolver syscall 49

**Дата:** 22 ноября 2026 года  
**Статус:** PASS в native-профиле GSL dispatcher; SAFE-05 остаётся открытым.

## Цель

Этап 552 уже проверял native-отказы syscall 49 на исходной статической странице, а этапы 527–528 подтвердили гостевой вывод и атомарный отказ на PTE-hole. Здесь закрывается отдельный пробел host-проверки: настоящий GSL dispatcher syscall 49 должен корректно разрешить поверхность в динамическом отображении, используя согласованные PTE, mapping и reverse metadata.

## Результат

Native Windows harness создал динамическое отображение страницы 264 по VA `0x800108000`, затем напрямую вызвал GSL resolver поверхности и syscall 49.

- Валидный динамический диапазон принят resolver-ом; PTE соответствует кадру и записям mapping/reverse metadata.
- Шесть отрицательных сценариев syscall 49 завершились отказом до изменения framebuffer: PTE только для чтения, supervisor-only, executable, отсутствующая PTE, несовпадающий физический кадр и диапазон с дырой на следующей PTE.
- После каждого отказа framebuffer оставался побайтно неизменным, а заданное состояние PTE сохранялось.
- Тест не изменяет код ядра, ABI или графическую политику. Успешное копирование пикселей из гостевого VA остаётся предметом QEMU-проверки, уже выполненной на этапах 527–528.

## Архитектурная запись

1. **Проблема.** Динамическая поверхность CPL3 может иметь PTE, reverse mapping и учёт отображения, отличные от первоначальной data page. Проверка только статического адреса не подтверждает корректность resolver-а для таких страниц.
2. **Выбор.** До чтения пикселей syscall 49 проверяет полномочие и весь диапазон через resolver; resolver сверяет пользовательские права и согласованность динамического PTE с mapping metadata. Запись в framebuffer начинается только после полного preflight.
3. **Связи.** Syscall 49, динамические отображения MEM, таблицы PTE, reverse metadata, права CPL3, буфер поверхности, framebuffer и native/QEMU harness.
4. **Если убрать или ослабить.** Несогласованный или неполный динамический диапазон может стать источником чужих/невалидных пикселей; запись до завершения проверки способна оставить частично обновлённый framebuffer.

## Проверки и ограничения

- `python -X utf8 -m py_compile tests/kernel/test_platform.py` — PASS.
- Native dynamic profile `GUSEVA_PLATFORM_SURFACE_DYNAMIC_ONLY=1 python -X utf8 -m unittest tests.kernel.test_platform.PlatformTests.test_common_objects_and_devices -v` — PASS, 1/1; resolver принял валидное динамическое отображение, 6 отказов сохранили framebuffer.
- Native static surface regression `GUSEVA_PLATFORM_SURFACE_ONLY=1 python -X utf8 -m unittest tests.kernel.test_platform.PlatformTests.test_common_objects_and_devices -v` — PASS, 1/1; пять некорректных описателей и PTE-hole отказаны без изменения framebuffer.
- QEMU не запускался: на этом этапе менялся только native harness. Гостевые доказательства сохранены в этапах 527–528.
- Не проверены конкурентное изменение PTE, повторный вход, SMP и полная K8-регрессия. Этап не закрывает SAFE-05.

## Резерв и область изменений

Предэтапный Office Git snapshot: `cc321cd9645c00ddf038b9f6e8a1dacec1a33b6f` (`571 — SAFE-05 syscall 49 dynamic native resolver`). Изменён только native harness и документация результата; исходники ядра и ABI не менялись.

## Файлы этапа

| Файл | Строк | Изменение | Назначение |
|---|---:|---:|---|
| `tests/kernel/test_platform.py` | 1233 | +20 строк к 1213-строчной версии этапа 570 | Изолированный dynamic native профиль syscall 49. |
| `docs/stages/KERNEL_STAGE_571.md` | 50 | новый | Полный протокол этапа и границы доказательств. |
| `docs/reports/control-center/SAFE-05-SYSCALL49-DYNAMIC-NATIVE-571.md` | 7 | новый | Краткий результат карточки Control Center. |
| `CHANGELOG.md` | 3681 | +6 | Журнал результата этапа. |
| `docs/roadmap/KERNEL_CHECKLIST.md` | 845 | +1 | Текущая точка, SAFE-05 и архив этапов. |
| `docs/roadmap/KERNEL_ROADMAP.md` | 1 | обновлённая строка | Последний этап. |
| `docs/architecture/РЕЕСТР_АРХИТЕКТУРНЫХ_РЕШЕНИЙ.md` | 149 | обновлено основание ARCH-SURFACE-01 | Связь механизма поверхности и подтверждённых этапов. |
| `TEMP/stage571-surface-dynamic-native.log` | 7 | новый | Успешный dynamic native профиль. |
| `TEMP/stage571-surface-static-regression.log` | 6 | новый | Успешная static regression. |
