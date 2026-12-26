# Этап 628 — BOOT-06: UEFI-профили QEMU и подготовка физической приёмки

**Результат: PASS для двух QEMU-профилей; BOOT-06 остаётся отложенным до проверки на физическом оборудовании.**

## Резервная точка

Перед этапом создан Office Git snapshot `6d491e82f3ce556c6fe99371bd250db06ea67168` в `backup/stage-snapshots`.

## Что проверено

Целевая сборка создана командой:

```powershell
python -X utf8 tools/host/build.py --out TEMP/stage628-boot06-standard
```

Host-проверка CPU расширена параметром `--uefi-profile`: `standard` использует обычный OVMF, `secure-code` — Secure-Boot-capable OVMF. Этот выбор **не включает и не проверяет политику Secure Boot**.

Для обоих профилей целевой пробник `tools/host/check_cpu_preflight.py` завершился PASS:

- `qemu64` прошёл UEFI-проверки, ядро вывело `KERNEL: ready`, `EFER=0xD00`, NXE установлен;
- `qemu64,-nx` был отклонён до входа в ядро с `BOOT: CPU REJECTED: NX unavailable`;
- результат одинаков для обычного и Secure-Boot-capable кода прошивки.

Машинные отчёты: `TEMP/stage628-boot06-standard-preflight.json` и `TEMP/stage628-boot06-secure-code-preflight.json`. Полная обычная `test_boot.py` здесь не является подходящим пробником: её критерий — стабильное состояние `KERNEL: halt`, тогда как интерактивный образ успешно достигает `KERNEL: ready` и продолжает работу. Таймаут этого теста не классифицирован как отказ UEFI.

## Граница результата

QEMU-проверка двух вариантов OVMF не заменяет загрузку с физической платы и не доказывает совместимость с ней. Для аппаратной кампании зафиксирована доступная конфигурация: MSI B550M PRO-VDH WIFI (MS-7C95), BIOS 2.L0 от 18.07.2024, AMD Ryzen 9 5900X, 32 GiB RAM, UEFI. Состояние Secure Boot не установлено.

Физическую загрузку, запись USB-носителя и изменение порядка загрузки на этом этапе не выполняли. BOOT-06 остаётся открытым и отложенным до аппаратной кампании согласно плану; этот пункт не блокирует работу над остальными механизмами ядра.

## Файлы этапа

- Изменён `tools/host/check_cpu_preflight.py`: добавлен выбор одного из двух OVMF code images и явное поле `secure_boot_enforced: false` в JSON-результате.
- Создан этот отчёт этапа.
- QEMU-артефакты и журналы сохранены в `TEMP/stage628-boot06-standard*`.

