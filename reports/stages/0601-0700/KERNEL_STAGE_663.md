# Этап 663 — DEV-03: поддерживаемые PS/2 ID через production Identify

**Статус:** PASS в границах синтетического CPL3/QEMU-транспорта; DEV-03 остаётся частичным.

## Цель

Проверить не только классификатор ID клавиатуры, но и полный общий Identify-протокол: поддерживаемые ответы `AB41` и `ABC1` должны пройти ту же последовательность команд и чтений, что и `AB83`. Неизвестный ID, неверный ACK и отсутствие ответа должны сохранять безопасные результаты отказа.

## Изменение

- Синтетический транспорт `platform_keyboard_identify_transport.gsl` теперь выдаёт `AB41` и `ABC1` в ответ на Identify; оба варианта проходят общий production `keyboard_device_identify` и классификатор.
- Проверочный компонент требует успешных результатов для `AB83`, `AB41`, `ABC1`, а также правильного отказа для `ABFF`, неверного ACK и молчащего устройства.
- Host acceptance сверяет все семь исходов, lifecycle snapshot, 14 возвращённых страниц, нулевые faults и отсутствие живых ресурсов.
- Первый QEMU запуск обнаружил только устаревший ожидаемый текст host-проверки. Ожидание обновлено, сборка и QEMU-прогон повторены; приведённые ниже результаты — после исправления.

## Проверки

1. `python tools/host/build.py --out TEMP/stage663-keyboard-ids --platform-case keyboard-identify-transport` — PASS.
2. `python tools/host/qemu_acceptance.py --build TEMP/stage663-keyboard-ids --timeout 90` — PASS, QEMU q35/TCG/UEFI, 128 МиБ, 1 CPU. Журнал: `PS2ID: PASS supported=1 ab41=1 abc1=1 unknown=2 bad-ack=0 silent=0`; один CPL3-компонент, 14 страниц возвращено, faults=0, ресурсы очищены.
3. `python tools/host/build.py --out TEMP/stage663-keyboard-standard --platform-case keyboard` — PASS.
4. `python tools/host/qemu_acceptance.py --build TEMP/stage663-keyboard-standard --timeout 90` — PASS, QEMU q35/TCG/UEFI, 128 МиБ, 1 CPU. Production keyboard-компонент обработал 2 события и 2 IRQ/ACK; `lost_events=0`, возвращено 14 страниц, faults=0, capabilities/requests/device leases/object references=0.

Идентификаторы образов: transport `797c610ebf238c5a236c6bd21a59e07216385d0cd11b8253fa03d3b927627e7b`; штатная клавиатура `f0e05a53873a207f1157b4cac6f18acfb410693b14f1923125fa1be677938345`.

## Границы

Ответы `AB41` и `ABC1` заданы синтетическим CPL3-транспортом; это подтверждает полный программный протокол, но не физические клавиатуры и не дополнительные модели QEMU. DEV-03 остаётся открытым до аппаратной приёмки и проверки совместимости реальных устройств. SMP и полная K8-регрессия этапом не проверялись.

## Изменённые файлы

| Файл | Изменение | Назначение |
|---|---:|---|
| `src/drivers/platform_keyboard_identify_transport.gsl` | +8 / −2, 67 строк | Ответы поддерживаемых ID и сквозные сценарии |
| `src/kernel/core/platform_acceptance.gsl` | +2 / −2 | Условие приёмки и итоговый маркер |
| `tests/kernel/test_boot.py` | +1 / −1 | Ожидаемый журнал QEMU |
| `tools/host/platform_check.py` | +7 / −6 | Семь исходов и проверка освобождения ресурсов |
| `docs/stages/KERNEL_STAGE_663.md` | создан | Отчёт этапа |
| `docs/reports/control-center/DEV-03-KEYBOARD-SUPPORTED-IDS-663.md` | создан | Краткая запись карточки |
| `TEMP/stage663-artifact-inventory.md` | создан | Размеры и хеши сборок и журналов |

Предэтапный Office Git snapshot: `d4e6b51bf7dcc95896d28233bcf199597fcb9710` (`office/backup/stage-snapshots`).
