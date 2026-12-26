# Этап 648 — IRQ-08: runtime-подтверждение LAPIC EOI

**Статус:** штатная IOAPIC-доставка и PIC fallback прошли целевую QEMU-проверку EOI; IRQ-08 остаётся открытым.
**Предэтапный Office Git snapshot:** `e3e07245ce5f126c7267f9bfa612ec6b70289ae5` (`backup/stage-snapshots`), отправка подтверждена.

## Цель и способ проверки

Проверить, что фактическая доставка IRQ через IOAPIC заканчивается записью в LAPIC EOI register, а PIC fallback не вызывает LAPIC EOI. До этапа 648 ядро уже вызывало `запись_eoi_локального_контроллера` для vector 80, но существующая приёмка не наблюдала MMIO-запись.

В `qemu_acceptance.py` добавлен опциональный `--трассировка-eoi-qemu`. QEMU trace-события включаются через QMP после UEFI и перед первым пользовательским кликом, поэтому отчёт не смешивает события прошивки с работой ядра. Приёмка сопоставляет внешние APIC-доставки vector 80 с записями в локальный APIC register `0xB0` (QEMU trace называет индекс регистра `0x0b`). Для PIC fallback ожидаются отсутствие APIC-доставок и отсутствие записей EOI.

## Результаты

| Профиль | Образ SHA-256 | APIC vector 80 | Записи LAPIC EOI | Результат |
|---|---|---:|---:|---|
| Штатная сборка, QEMU q35/TCG, 128 МиБ, 1 CPU | `a2dd8b9353e6f3898f0673fdda918397abd35885f770da899a72a53749090352` | 25 | 25 | PASS: каждая доставка vector 80 получила EOI |
| MADT duplicate-source fault injection, тот же QEMU профиль | `d3ca0cacd1cdd939b3bee303bcd13896d8bdd05a4bbbdf38f43fcd999712f481` | 0 | 0 | PASS: PIC fallback не посылает LAPIC EOI |

В runtime trace штатного сценария 50 строк: 25 записей `apic_deliver_irq ... vector 80` чередуются с 25 `apic_register_write register 0x0b = 0x0`. В fallback trace пуст; загрузочный журнал подтверждает обработчик PIC IRQ12. Обе сборки прошли полный сценарий кликов стола: Hub изменил 102 960 пикселей, терминал виден и принимает ввод, после закрытия остаток 0 пикселей, faults=0.

`build_state.validate` подтвердил текущий fingerprint и целостность обоих EFI/disk образов. `py_compile` для host-приёмки и `git diff --check` прошли. Ранее первая трассировочная проба включала QEMU trace с начала прошивки и смешивала её APIC activity с runtime; итоговая проверка включает события динамически после UEFI.

## Границы

Подтверждена обработка мышиного IRQ12 через IOAPIC vector 80 и фактическая запись EOI в QEMU, а также нулевой LAPIC EOI на выбранном PIC fallback-сценарии. Это не физическая проверка контроллера. Этап не закрывает IRQ-08 и не проверяет APIC timer, IPI, SMP, полную K8-регрессию или физическое оборудование. Код ядра и его ABI на этапе не менялись.

## Изменённые и созданные файлы

| Файл | Назначение | Строки этапа (+/−) | Всего строк |
|---|---|---:|---:|
| `tools/host/qemu_acceptance.py` | Опциональная runtime-трассировка APIC-доставок и EOI через QMP/QEMU | +57 / −6 | 3865 |
| `docs/roadmap/KERNEL_CHECKLIST.md` | Отметка доказанного EOI без закрытия IRQ-08 | +2 / −2 (2 пункта обновлены) | 903 |
| `docs/roadmap/KERNEL_ROADMAP.md` | Результат этапа 648 | +2 / −0 | 31 |
| `CHANGELOG.md` | Хронологический итог этапа и ограничения | +6 / −0 | 4186 |
| `docs/stages/KERNEL_STAGE_648.md` | Этот подробный отчёт | создан | 47 |
| `docs/reports/control-center/IRQ-08-LAPIC-EOI-TRACE-648.md` | Краткая сводка для CRM-карточки | создан | 1 |

Другие файлы исходников ядра не менялись. Stage-local изменение `qemu_acceptance.py` относительно snapshot 648 — +57/−6 строк; изменения, существовавшие до snapshot, в этот подсчёт не входят.

## Артефакты `TEMP`

| Каталог | Образ SHA-256 | Файлов | `BOOTX64.EFI` / `guseva-p0.img` | JSON отчёт / `boot.log` / EOI trace |
|---|---|---:|---:|---:|
| `TEMP/stage648-normal/` | `a2dd8b9353e6f3898f0673fdda918397abd35885f770da899a72a53749090352` | 98 | 1 949 696 / 17 825 792 байт | 1168 / 1083 / 50 строк |
| `TEMP/stage648-pic-fallback/` | `d3ca0cacd1cdd939b3bee303bcd13896d8bdd05a4bbbdf38f43fcd999712f481` | 96 | 1 950 720 / 17 825 792 байт | 599 / 504 / 0 строк |

В обоих каталогах `build-report.json` — 220 строк. PPM-снимки `hub-open.ppm`, `hub-terminal.ppm` и `hub-closed.ppm` — по 3 072 016 байт каждый. Консольные журналы сохранены отдельно: `TEMP/stage648-normal-build-console.log`, `TEMP/stage648-normal-qemu-console.log`, `TEMP/stage648-fallback-build-console.log`, `TEMP/stage648-fallback-qemu-console.log`.
