# Этап 652 — DEV-03: идентификация клавиатуры PS/2

**Статус:** целевой keyboard/QEMU-профиль принят; DEV-03 остаётся открытым.

**Предэтапный Office Git snapshot:** `85eea3230ae028d712b95360d82de17409e763df`.

## Результат

CPL3-драйвер клавиатуры теперь отдельно от self-test i8042 проверяет само устройство командой PS/2 Identify `0xF2`. Он требует ACK `0xFA`, читает пару ID и принимает известные ID `AB83`, `AB41` и `ABC1`. Нет ответа — результат `KEYBOARD:DEVICE:ABSENT`, код выхода 7703; неизвестная пара — `KEYBOARD:DEVICE:UNSUPPORTED`, код 7704. Поддерживаемое устройство выводит `KEYBOARD:DEVICE:SUPPORTED` и продолжает обычную настройку и приём событий. Текущий stage проверил supported-ветку; absent/unsupported ветки собраны, но отдельно гостевыми сценариями не проверялись.

## Проверка

| Проверка | Результат |
|---|---|
| Сборка `python tools/host/build.py --platform-case keyboard --out TEMP/stage652-keyboard` | PASS |
| QEMU acceptance `python tools/host/qemu_acceptance.py --build TEMP/stage652-keyboard --timeout 45` | PASS, exit 0; полный JSON сохранён в `TEMP/stage652-keyboard/acceptance-console.txt` |
| Профиль | QEMU 11.1, q35/TCG, 128 МиБ, 1 CPU |
| Образ | SHA-256 `39158ae9a9f2892a5cb9cb0842233487617a50d0edab66417bf59988555b7333` |
| События гостя | `KEYBOARD:DEVICE:SUPPORTED` → `KEYBOARD:READY` → `KEYBOARD:DONE` → `KERNEL:halt` |
| Сводка компонентов | 1 компонент создан и завершён; IRQ events/ACK 2/2; returned pages 14; faults 0 |
| Очистка | live device leases, IPC requests, capabilities и object references = 0; частное отображение проверено |
| Ввод | scan code 30, pressed 0, очередь 2 события, потерянных событий 0 |
| Защита страниц | W^X включён; User-доступ к kernel mapping отсутствует; W+X страниц 0; APIC MMIO обработан отдельно |
| `python -m unittest tests.kernel.test_protection -v` | 4 теста PASS, включая новый APIC MMIO тест |

## Исправленные проверки acceptance

- Для самостоятельного keyboard-профиля проверяется фактическая supervisor status screen, которую он оставляет после штатного завершения, а не палитра начального рабочего стола.
- IDT-проверка учитывает, что внешний APIC vector 80 в standalone keyboard-профиле использует IST 0.
- Защита страниц принимает только явно переданные для q35-профиля страницы IOAPIC/LAPIC `0xFEC00000` и `0xFEE00000` как supervisor RW+PWT+PCD+NX. Unit test отвергает executable, cacheable и User-варианты.
- Восстановленный Stage 299 platform checker получил профильную норму 14 возвращаемых страниц keyboard-драйвера и не ожидает виртуальную резервацию или живую PTE-цепочку после выхода компонента. Для него оставлены остальные проверки conservation и cleanup.

## Границы

Этап подтверждает только поддерживаемую PS/2-клавиатуру в QEMU. Он не доказывает обнаружение отсутствующей клавиатуры при рабочем контроллере и не прогоняет неизвестный ID. Идентификация мыши не добавлена. Обычный mouse-профиль остаётся отдельной проблемой: в предыдущей попытке он остановился до READY на `IOAPIC mask readback=1`. Физическое оборудование, USB/HID и полный каталог устройств не проверялись. Поэтому DEV-03 остаётся незавершённым.

## Файлы и артефакты

Полный список 76 файлов output build/QEMU, с количеством строк для текстовых файлов и размером, — инвентарь (материал в рабочем архиве) (82 строки). Acceptance JSON — 466 строк, 25 953 байта; EFI — 1 328 128 байт; `guseva-p0.img` — 17 825 792 байта; PNG экрана — 6 845 байт.

Изменённые файлы относительно предэтапного snapshot:

| Файл | Назначение | Строк всего | Дельта +/− |
|---|---|---:|---:|
| `src/drivers/platform_keyboard.gsl` | Identify, ID-классификация, исходы absent/unsupported | 236 | +68/−1 |
| `tools/host/qemu_acceptance.py` | Keyboard screen, vector 80 IST и MMIO-профиль приёмки | 3943 | +10/−5 |
| `tools/host/platform_check.py` | Проверки завершённого keyboard-профиля: 14 страниц, cleanup и отсутствие reservation/PTE chain | 4713 | +13/−3 |
| `tools/host/protection_check.py` | Явные supervisor MMIO mapping-права | 118 | +6/−1 |
| `tests/kernel/test_protection.py` | Валидный и отвергаемые APIC MMIO PTE-сценарии | 124 | +21/−0 |
| `docs/roadmap/KERNEL_CHECKLIST.md` | Статус и доказательства DEV-03 | 903 | +1/−1 |
| `docs/roadmap/KERNEL_ROADMAP.md` | Актуальная точка этапа | 38 | +2/−0 |
| `CHANGELOG.md` | История и ограничения этапа | 4212 | +7/−0 |
| `docs/stages/KERNEL_STAGE_652.md` | Отчёт этапа | 55 | создан |
| `docs/reports/control-center/DEV-03-PS2-KEYBOARD-ID-652.md` | Отчёт карточки | 19 | создан |
| `TEMP/stage652-keyboard-artifact-inventory.md` | Полный перечень build/QEMU output | 82 | создан |
