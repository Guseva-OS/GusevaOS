# Этап 572 — SAFE-05: dynamic copy-in дескриптора syscall 49

**Дата:** 22 ноября 2026 года  
**Статус:** PASS в native-профиле GSL dispatcher; SAFE-05 остаётся открытым.

## Цель

Этап 571 проверил динамическую PTE поверхность, на которую указывали пиксели, но сам 40-байтовый дескриптор оставался в исходной data page. Этап 572 проверяет, что syscall 49 получает поля дескриптора из физического кадра динамического CPL3-отображения и соблюдает порядок валидации до обращения к framebuffer.

## Результат

Native Windows harness разместил дескриптор по динамическому VA `0x800108080` в странице 264, с валидным PTE и согласованными mapping/reverse metadata.

- Валидные поля дескриптора были прочитаны: syscall дошёл до отдельной проверки пиксельного диапазона и вернул `IPC_BAD_POINTER` из-за намеренно отсутствующей PTE страницы 265.
- Затем ширина была заменена на ноль. Syscall вернул `IPC_BAD_MESSAGE`, то есть отверг некорректную геометрию до проверки диапазона пикселей.
- В обоих случаях framebuffer остался побайтно неизменным, PTE дескриптора сохранился.
- Ядро, ABI и графическая политика не менялись; добавлен отдельный режим native harness.

## Архитектурное решение

1. **Проблема.** Дескриптор syscall 49 — такой же CPL3-буфер, как пиксели. Проверка только статического адреса не подтверждает чтение полей из динамического кадра и правильный порядок отказов.
2. **Выбор.** Dispatcher получает поля дескриптора через проверенные пользовательские кадры. Сначала проверяются все поля и геометрия; затем — полный пиксельный диапазон; запись в framebuffer допустима только после обоих этапов.
3. **Связи.** Syscall 49, dynamic PTE resolver, mapping/reverse metadata, права User, геометрия поверхности, framebuffer и native/QEMU acceptance harness.
4. **Если убрать или изменить.** Чтение только исходной data page ломало бы дескрипторы из динамических отображений; изменение порядка проверок могло бы скрыть ошибку дескриптора за отказом пиксельного адреса или допустить частичный вывод.

## Проверки и ограничения

- `python -X utf8 -m py_compile tests/kernel/test_platform.py` — PASS.
- Dynamic descriptor profile `GUSEVA_PLATFORM_SURFACE_DESCRIPTOR_DYNAMIC_ONLY=1 python -X utf8 -m unittest tests.kernel.test_platform.PlatformTests.test_common_objects_and_devices -v` — PASS, 1/1; valid copy-in, `IPC_BAD_POINTER` для pixel PTE-hole, `IPC_BAD_MESSAGE` для нулевой ширины, framebuffer unchanged.
- Соседний dynamic pixel profile `GUSEVA_PLATFORM_SURFACE_DYNAMIC_ONLY=1 ...` — PASS, 1/1; шесть отказов атомарны.
- Static syscall 49 regression `GUSEVA_PLATFORM_SURFACE_ONLY=1 ...` — PASS, 1/1; пять некорректных описателей и PTE-hole отказаны атомарно.
- QEMU не запускался. Гостевые положительные сценарии syscall 49 остаются доказательствами этапов 527–528.
- Не проверены конкурентное изменение PTE, повторный вход, SMP и K8; SAFE-05 не закрыт.

## Резерв и файлы этапа

Предэтапный Office Git snapshot: `ad23f23362ed28f9e6433ee2b7103c6dcce96149` (`572 SAFE-05 syscall49 dynamic descriptor native`). Исходники ядра и ABI не менялись.

Строки в таблице отражают состояние сразу после этапа:

| Файл | Строк | Изменение | Назначение |
|---|---:|---:|---|
| `tests/kernel/test_platform.py` | 1264 | +31 к 1233-строчной версии этапа 571 | Dynamic descriptor native профиль syscall 49. |
| `docs/stages/KERNEL_STAGE_572.md` | 52 | новый | Полный протокол и границы доказательств. |
| `docs/reports/control-center/SAFE-05-SYSCALL49-DYNAMIC-DESCRIPTOR-572.md` | 5 | новый | Краткий результат для карточки центра. |
| `CHANGELOG.md` | 3687 | +6 | История этапа. |
| `docs/roadmap/KERNEL_CHECKLIST.md` | 846 | +1 | Текущая точка SAFE-05 и архив этапа. |
| `docs/roadmap/KERNEL_ROADMAP.md` | 1 | обновлённая строка | Последний этап. |
| `docs/architecture/РЕЕСТР_АРХИТЕКТУРНЫХ_РЕШЕНИЙ.md` | 149 | обновлено основание ARCH-SURFACE-01 | Связь решения и накопленных доказательств. |
| `TEMP/stage572-surface-descriptor-dynamic-native.log` | 7 | новый | Успешный профиль дескриптора. |
| `TEMP/stage572-surface-dynamic-regression.log` | 7 | новый | Успешная динамическая pixel-регрессия. |
| `TEMP/stage572-surface-static-regression.log` | 7 | новый | Успешная статическая регрессия. |
