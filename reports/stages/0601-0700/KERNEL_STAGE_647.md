# Этап 647 — IRQ-08: отклонение дубликатов и зарезервированных MADT override flags

**Статус:** два целевых отказных сценария и обычная сборка прошли QEMU; IRQ-08 остаётся открытым.
**Предэтапный Office Git snapshot:** `83cfa98026f11423d15b61c7221c4653c05baf5d` (`backup/stage-snapshots`).

## Цель и изменение

Продолжена проверка разбора MADT из этапов 642–645. В тестовых EFI-сборках повреждается одна ISA source override запись при сохранении структуры и пересчёте checksum: во втором случае дублируется source IRQ, в третьем выставляется зарезервированный бит flags. UEFI должен отклонить всю MADT и не публиковать частичные APIC-метаданные; управление IRQ12 остаётся на PIC.

Добавлены два значения `--проверка-ошибки-madt`: `madt-дубликат-override` и `madt-reserved-flags`. Инъекции ограничены тестовой сборкой. Приёмка требует маркер конкретной инъекции, структурный отказ до публикации APIC metadata, работу PIC IRQ12, равенство счётчиков IRQ/ACK и пустую очередь устройства. Оба отказных профиля включают сквозную QEMU click-проверку стола.

## Проверки

| Сценарий | Образ SHA-256 | Результат |
|---|---|---|
| Дублированный ISA source в MADT override, QEMU q35/TCG, 128 МиБ, 1 CPU | `d3ca0cacd1cdd939b3bee303bcd13896d8bdd05a4bbbdf38f43fcd999712f481` | PASS: MADT отвергнута; APIC metadata не опубликованы; PIC IRQ12 работает; 26 доставок = 26 ACK; очередь пуста |
| Зарезервированный бит в flags ISA override, QEMU q35/TCG, 128 МиБ, 1 CPU | `26a02832fcbf3b8752279b18fb51a3e681eb1024499aa2edc68502eabf8f81aa` | PASS: MADT отвергнута; APIC metadata не опубликованы; PIC IRQ12 работает; 26 доставок = 26 ACK; очередь пуста |
| Обычная сборка без инъекции, QEMU q35/TCG, 128 МиБ, 1 CPU | `a2dd8b9353e6f3898f0673fdda918397abd35885f770da899a72a53749090352` | PASS: штатная доставка и desktop click acceptance |

Во всех трёх сценариях Hub изменил 102 960 пикселей, окно терминала открылось, а закрытие вернуло сцену с остатком 0 пикселей; `isolated_faults=0`. В отказных сценариях `partial_apic_metadata_published=false`, `pic_irq12_dispatched=true`, `pending_device_events=[]`. `py_compile` для `build_impl.py` и `qemu_acceptance.py`, а также `git diff --check` изменённых исходников прошли.

## Границы

Этап проверяет два класса некорректных ISA override записей в QEMU/OVMF и штатный desktop профиль. Он не завершает IRQ-08: остаётся отдельная runtime-проверка учёта EOI и аудит оставшихся критериев IRQ-08. Не проверялись APIC timer, IPI, SMP, физическое оборудование и полная K8-регрессия. SMP не является частью KERNEL 1.0.

## Изменённые файлы

| Файл | Назначение | Изменение этапа | Всего строк |
|---|---|---:|---:|
| `src/boot/uefi/x86_64/uefi_entry.S` | Тестовая мутация MADT для двух дополнительных отказов | +69 / −7 | 1185 |
| `tools/host/build_impl.py` | Выбор тестовых режимов и передача режима сборке | +5 / −3 | 668 |
| `tools/host/qemu_acceptance.py` | Маркеры тестов, PIC IRQ/ACK и desktop acceptance | +20 / −1 | 3814 |
| `docs/roadmap/KERNEL_CHECKLIST.md` | Актуальная точка и статус IRQ-08 | 0 / 0 (2 строки обновлены) | 903 |
| `docs/roadmap/KERNEL_ROADMAP.md` | Результат этапа 647 | +1 / −0 | 29 |
| `CHANGELOG.md` | Хронологическая запись этапа | +6 / −0 | 4180 |
| `docs/stages/KERNEL_STAGE_647.md` | Этот отчёт | — | 49 |
| `docs/reports/control-center/IRQ-08-MADT-OVERRIDES-647.md` | Сводка этапа в истории CRM-карточки | +1 / −0 | 1 |

## Артефакты в `TEMP`

Каждая папка содержит по 95 файлов, включая EFI, disk image, build/QEMU JSON reports, загрузочный журнал и три PPM-снимка desktop/Hub/terminal.

| Каталог | Образ SHA-256 | BOOTX64.EFI | guseva-p0.img | `interactive-report.json` / `boot.log` |
|---|---|---:|---:|---:|
| `TEMP/stage647-madt-duplicate/` | `d3ca0cacd1cdd939b3bee303bcd13896d8bdd05a4bbbdf38f43fcd999712f481` | 1 950 720 байт | 17 825 792 байта | 610 / 522 строк |
| `TEMP/stage647-madt-reserved/` | `26a02832fcbf3b8752279b18fb51a3e681eb1024499aa2edc68502eabf8f81aa` | 1 950 720 байт | 17 825 792 байта | 612 / 524 строк |
| `TEMP/stage647-normal/` | `a2dd8b9353e6f3898f0673fdda918397abd35885f770da899a72a53749090352` | 1 949 696 байт | 17 825 792 байта | 1159 / 1081 строк |

Console logs сборки/QEMU сохранены рядом с этими каталогами: `TEMP/stage647-*-build-console.log` и `TEMP/stage647-*-qemu-console.log`.
