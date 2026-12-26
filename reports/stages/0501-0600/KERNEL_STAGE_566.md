# Этап 566 — SAFE-05: syscall 72 действительно проверяет права PTE

**Статус: PASS в CPL3/QEMU на одном CPU. SAFE-05 остаётся открытым.**

## Найденная ошибка в прежнем доказательстве

Этап 563 передавал в syscall 72 адрес кода `34359738368`, но syscall предварительно принимал только data-диапазон `[34360786944, 34360791040)`. Адрес кода отбрасывался функцией `platform_user_range` до обращения к PTE resolver. Поэтому прежний PASS доказывал лишь отказ на границе диапазона и сохранность слова, но не проверку `RO/X`.

## Исправление

Syscall 72 теперь проверяет полный приватный user-диапазон компонента через `platform_component_user_range`. Это лишь проверка границ и переполнения. Затем `диспетчер_кадр_пользовательского_буфера(..., true)` сверяет принадлежащую компоненту PTE и требует User/RW/NX. Кодовая страница попадает в разрешённый диапазон, но не проходит writable/NX-проверку.

Guest-сценарий этапа 563 повторно использован: CPL3 читает слово реальной `User/RO/X` code page, передаёт совпадающий expected и replacement с отличающимся битом, получает `IPC_BAD_POINTER`, затем читает неизменённое слово. Теперь этот путь доходит до проверки PTE.

## Проверка

- Сборка: `python -X utf8 tools/host/build.py --out TEMP/safe05-cas-pte-566 --platform-case ожидание-многих` — PASS.
- `python -X utf8 tests/kernel/test_boot.py --build TEMP/safe05-cas-pte-566 --timeout 60` — PASS.
- `python -X utf8 tools/host/qemu_acceptance.py --build TEMP/safe05-cas-pte-566 --timeout 60` — PASS.
- Обе QEMU-приёмки требуют и обнаружили `SAFE05_CAS_RO_GUEST_PASS`. Образ один и тот же: SHA-256 `be3698114d72d09a162ec166a3ac8a2bf1d5fd57c1570d39fbf29a367107442a`.
- Профиль q35/TCG, 128 МиБ, 1 CPU, два компонента; возвращено 43 страницы, faults и остаточные capability/request/device-lease/object-reference счётчики — 0.
- Полные логи: `TEMP/safe05-cas-pte-566-build.log` (202 строки), `TEMP/safe05-cas-pte-566-test-boot.log` (561 строка), `TEMP/safe05-cas-pte-566-qemu-acceptance.log` (562 строки).

## Архитектурный смысл

1. **Проблема.** Syscall записи не должен обходить защиту `RO/X` только потому, что выполняет store через kernel physical mapping.
2. **Выбор.** Допустить адрес в пределах приватного user-пространства, а разрешение записи определять по PTE, принадлежности кадра и флагам User/RW/NX. Предварительная проверка диапазона сама по себе не считается проверкой права.
3. **Связи.** Syscall 72, `platform_component_user_range`, frame/reverse-map resolver, флаги PTE, CPL3 loader и гостевой QEMU-приёмщик.
4. **Если ослабить PTE-проверку.** Компонент сможет менять собственную кодовую страницу через kernel mapping, обходя запрет записи в исполняемый код. Этот этап подтверждает один UP-сценарий и не доказывает SMP-атомарность.

## Изменённые файлы и число строк

Относительно backup этапа 566:

- `src/kernel/core/platform_runtime.gsl` — **+3 / −2 строки**.
- `docs/stages/KERNEL_STAGE_563.md` — **+7 / −7**, всего 40 строк; уточнён прежний предел доказательства.
- `docs/reports/control-center/SAFE-05-SYSCALL72-RO-CAS-GUEST-563.md` — **+6 / −8**, всего 11 строк.
- `docs/architecture/РЕЕСТР_АРХИТЕКТУРНЫХ_РЕШЕНИЙ.md` — **+1 / −1**, всего 138 строк.
- `docs/roadmap/KERNEL_CHECKLIST.md` — **+5 / −4**, всего 839 строк; `docs/roadmap/KERNEL_ROADMAP.md` — **+1 / −1**, 1 строка.
- `CHANGELOG.md` — **+8 / −2**, всего 3649 строк.
- Созданы `docs/stages/KERNEL_STAGE_566.md` (47 строк, включая ведомость) и `docs/reports/control-center/SAFE-05-SYSCALL72-RO-CAS-PTE-566.md` (32 строки, включая ведомость).
- Логи: build — 202 строки, `test_boot` — 561, `qemu_acceptance` — 562.

## Backup

До правок отправлена правильная копия этапа: `7255a28a952d8fb6fab7a83fecf50d57b159ae0e` (`566 — SAFE-05: syscall72 проверяет RO/X через PTE resolver`).

