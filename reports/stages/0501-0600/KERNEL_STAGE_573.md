# Этап 573 — SAFE-05: динамический дескриптор syscall 49 через границу PTE

**Дата:** 22 ноября 2026 года  
**Статус:** PASS в native-профиле GSL dispatcher; SAFE-05 остаётся открытым.

## Цель

Этап 572 проверил dynamic descriptor copy-in, когда все пять qword находятся внутри одной PTE. Остался случай, когда 40-байтовый дескриптор пересекает границу двух динамических страниц и часть структуры отсутствует.

## Результат

Native harness разместил дескриптор с VA `0x800108ff0`: первые два поля находятся в динамической странице 264, остальные три — в динамической странице 265. Оба PTE имеют согласованные mapping/reverse metadata.

- При валидной геометрии dispatcher прочитал все поля через границу и дошёл до отдельной проверки пикселей. Намеренно отсутствующая PTE страницы 266 вернула `IPC_BAD_POINTER`; framebuffer остался неизменным.
- Нулевая ширина вернула `IPC_BAD_MESSAGE` до проверки пиксельного диапазона.
- После снятия PTE страницы 265 чтение дескриптора отказало с `IPC_BAD_POINTER`; framebuffer не изменился.
- PTE страницы 264 и заданная конфигурация страницы 265 сохранились после сценариев.
- Первый прогон поймал неверный oracle в тесте: ожидался `IPC_BAD_MESSAGE` для отсутствующей PTE дескриптора. Ветка syscall 49 оставляет `IPC_BAD_POINTER` до успешного чтения полей; ожидание исправлено, полный профиль повторно прошёл.

## Архитектурное решение

1. **Проблема.** Структура CPL3 может пересекать динамические PTE. Проверка каждой страницы по отдельности или только чтение структуры в одной странице не доказывают правильное поведение через границу.
2. **Выбор.** Dispatcher проверяет кадр каждого поля дескриптора, включая поля на второй PTE, до разбора геометрии и полного пиксельного диапазона. Отсутствующий кадр дескриптора остаётся отказом указателя; неверные поля доступного дескриптора получают отказ сообщения.
3. **Связи.** Syscall 49, dynamic page map и reverse map, PTE/User-права, descriptor field copy-in, валидация геометрии, pixel range resolver и framebuffer.
4. **Если убрать или изменить.** Неполное чтение может принять усечённый дескриптор либо начать вывод при непроверенном диапазоне; неверная классификация отказа затруднит обработку повреждённых указателей приложением.

## Проверки и границы

- `python -X utf8 -m py_compile tests/kernel/test_platform.py` — PASS.
- Dynamic cross-PTE descriptor profile — PASS, 1/1: валидный copy-in, pixel PTE-hole `IPC_BAD_POINTER`, нулевая ширина `IPC_BAD_MESSAGE`, отсутствующая descriptor PTE `IPC_BAD_POINTER`, framebuffer unchanged.
- Этап 572 dynamic descriptor profile повторно пройден — PASS, 1/1.
- Статический syscall 49 refusal profile повторно пройден — PASS, 1/1.
- QEMU не запускался; положительный гостевой путь и гостевой descriptor через границу проверены в пределах этапов 527–528.
- Не проверены конкурентное изменение PTE, повторный вход, SMP и K8. SAFE-05 остаётся открытым.

## Резерв и файлы этапа

Предэтапный Office Git snapshot: `6207523de7c2fa28795087712d76a7771f9ba5a7` (`573 SAFE-05 syscall49 cross-PTE dynamic descriptor native`). Исходники ядра и ABI не менялись.

| Файл | Строк | Изменение | Назначение |
|---|---:|---:|---|
| `tests/kernel/test_platform.py` | 1307 | +43 к этапу 572 (1264 строки) | Cross-PTE dynamic descriptor native profile. |
| `docs/stages/KERNEL_STAGE_573.md` | 51 | новый | Полный протокол и границы доказательств. |
| `docs/reports/control-center/SAFE-05-SYSCALL49-DYNAMIC-CROSS-PTE-DESCRIPTOR-573.md` | 5 | новый | Краткий результат карточки Control Center. |
| `CHANGELOG.md` | 3693 | +6 | История этапа. |
| `docs/roadmap/KERNEL_CHECKLIST.md` | 847 | +1 | Текущая точка SAFE-05 и архив этапов. |
| `docs/roadmap/KERNEL_ROADMAP.md` | 1 | обновлённая строка | Последний этап. |
| `docs/architecture/РЕЕСТР_АРХИТЕКТУРНЫХ_РЕШЕНИЙ.md` | 149 | основание ARCH-SURFACE-01 дополнено | Связь решения и доказательств. |
| `TEMP/stage573-surface-cross-pte-dynamic-descriptor-native-r2.log` | 7 | новый | Успешный cross-PTE dynamic профиль после уточнения oracle. |
| `TEMP/stage573-surface-cross-pte-dynamic-descriptor-native.log` | 25 | новый | Первый прогон зафиксировал ошибочное ожидание IPC_BAD_MESSAGE; oracle исправлен на IPC_BAD_POINTER по ветке dispatcher. |
| `TEMP/stage573-surface-descriptor-dynamic-regression.log` | 7 | новый | Повторная проверка этапа 572. |
| `TEMP/stage573-surface-static-regression.log` | 7 | новый | Повторная статическая регрессия. |
