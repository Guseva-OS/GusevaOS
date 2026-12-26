# Этап 1033 — SAFE-09: Secure Boot для подписанного EFI-контейнера

**Статус: PASS в ограниченной UP/QEMU кампании, 4/4 сценария. SAFE-09, критерий 4 остаётся частичным и открытым.**

Предэтапный Office snapshot: `26651cff030a3af212ea650dc68f5cb5e332e89a` (`refs/guseva-backups/office-stage-snapshots`).

## Цель и граница

Проверить, что UEFI Secure Boot отделяет доверенный подписанный загрузочный образ от образа неизвестного издателя и обнаруживает изменение подписанного содержимого. Затем проверить, что неизменённый подписанный EFI не принимает изменённый внешний `BOOT.MAN`.

В качестве учебного trust anchor использован временный самоподписанный сертификат `CN=Guseva OS QEMU Test`, SHA-256 fingerprint `4F:33:D9:48:74:F6:A0:A5:EF:DB:A4:53:0A:D7:36:05:8C:F0:A4:9D:F8:8D:E7:C8:DC:63:7E:3E:30:F3:BC:E6`. Он записан в тестовые `PK`, `KEK` и `db`; `SecureBootEnable=01`. Это лабораторный ключ, не производственный ключ Guseva OS.

## Приёмка

QEMU 11.1.0, `q35/TCG`, `qemu64`, 128 MiB, один CPU, без графического окна. Для каждого сценария использована отдельная копия начального EFI variable store с тем же trust database.

| Сценарий | Наблюдаемый результат | Итог |
|---|---|---|
| EFI подписан сертификатом из тестовой `db` | `BOOT: UEFI entered` → `BOOT: manifest loaded` → `BOOT: ExitBootServices OK` → `KERNEL: ready` | PASS |
| EFI корректно подписан неизвестным этой `db` сертификатом | UEFI: `Access Denied -- rejected probably by Secure Boot`; гостевой debug-порт пуст | PASS |
| После подписания изменён байт внутри встроенного `app1.gup` | UEFI отклонил EFI с `Access Denied`; debug-порт пуст. Изменён ровно один байт по смещению 1 443 744 в payload GUP1 | PASS |
| EFI остаётся доверенно подписанным, изменён один байт внешнего `BOOT.MAN` | EFI начал работу, сообщил `manifest differs from embedded trusted copy`, затем `BOOT: FAILED`; `ExitBootServices` и вход в ядро не произошли | PASS |

Подпись положительного EFI независимо принята `sbverify` с тестовым сертификатом. Подпись образа неизвестного издателя валидна с его сертификатом, но проверка сертификатом из тестовой `db` завершилась отказом. Однобайтовая модификация уже подписанного EFI также не прошла проверку подписи. QEMU-журналы содержат явный отказ UEFI для обоих случаев.

Сводный JSON и исходные serial/debug журналы: `work/stage1033-secureboot-tools/secureboot-campaign.json` (материал в рабочем архиве). Основной образ с доверенной подписью: SHA-256 `9df42b59c81e9a34326321c144fec320f3fc641df1b1cc53876c3b97d22b3185`; EFI Secure Boot firmware: `9c0155a4ab5ae5cd53d743f6ce8e50d228704020f188412d81e97953bd95776f`; исходный встроенный манифест: `827b4ce15a72cc334588d365d4aece26eb1e40eb9078997f3901857fb7ed04c`.

## Вывод по SAFE-09

Подтверждена проверка подписи целого EFI-образа в QEMU Secure Boot: подмена неподписанным/чужим EFI и изменение байта пакета внутри уже подписанного EFI отвергаются до входа в гостевое ядро. Для доверенно подписанного EFI подтверждён и ранее реализованный exact-image pin внешнего `BOOT.MAN`.

Это не является отдельной подписью GUP1-пакетов, не проверяет публикацию пакета в активный каталог ядра и не реализует защищённое обновление системного store. Отдельный package store, доверенный update manifest, атомарное переключение active generation и отказ неподписанного внешнего CPL3-пакета до запуска остаются незавершёнными. Тестовый ключ нельзя использовать как ключ выпуска. Физический компьютер не подключён и не проверялся.

**Критерий 4 не закрыт; SAFE-09 остаётся открытым.** Следующий инженерный шаг — определить формат/проверку доверенного пакета и привязать её к boot trust anchor, затем реализовать отказ до публикации/запуска и защищённое обновление. Это отдельная реализация; данный этап только подтвердил UEFI trust boundary.

## Файлы этапа

| Путь | Назначение | Строки / изменение |
|---|---|---:|
| `docs/stages/KERNEL_STAGE_1033.md` | Полный отчёт и ограничения этапа | 59 строк (новый) |
| `docs/reports/control-center/SAFE-09-SECURE-BOOT-1033.md` | Краткая карточка приёмки | 7 строк (новый) |
| `docs/architecture/FILE_SERVICE_CONTRACT.md` | Результат и оставшиеся критерии SAFE-09/4 | 166 строк; +1 / −1 относительно snapshot |
| `docs/roadmap/KERNEL_CHECKLIST.md` | Индекс этапов и открытое состояние SAFE-09 | 2377 строк; +2 / −1 относительно snapshot |
| `docs/roadmap/KERNEL_ROADMAP.md` | Новая проверенная точка | 817 строк; +2 / −1 относительно snapshot |
| `CHANGELOG.md` | Запись результата 1033 | 13197 строк; +7 относительно snapshot |
| `work/stage1033-secureboot-tools/run_secureboot_campaign.py` | Повторяемый четырёхсценарный QEMU запуск | 125 строк |
| `work/stage1033-secureboot-tools/secureboot-campaign.json` | Машинные результаты четырёх QEMU запусков и журналы | 81 строка JSON |
| `work/stage1033-secureboot-tools/{trusted-signed,untrusted-signer,post-sign-tamper,trusted-efi-manifest-tampered}-*.log` | Первичные QEMU serial/debug/stderr журналы; на сценарий соответственно 2/68/0, 2/0/0, 2/0/0 и 2/15/0 строк | текстовые журналы |
| `work/stage1033-secureboot-tools/keys/{guseva-signed,untrusted-signed,post-sign-tampered,trusted-efi-manifest-tampered}.img` | Четыре независимые ESP/EFI фикстуры приёмки | по 17 825 792 байта каждая |
| `work/stage1033-secureboot-tools/keys/BOOTX64.post-sign-tampered.EFI` | EFI для post-sign tamper контроля; ровно один изменённый байт | 2 007 584 байта |
| `work/stage1033-secureboot-tools/keys/BOOTX64.package-tampered.signed.EFI` | Промежуточный exploratory fixture, не использован в принятой кампании | 2 007 584 байта |
| `work/stage1033-secureboot-tools/run_negative_controls.py`, `run_manifest_tamper.py` | Промежуточные диагностические запуски, заменены единым повторяемым скриптом | 34 и 29 строк |
| `work/stage1033-secureboot-tools/secureboot-negative-controls.json`, `trusted-efi-manifest-tampered.json` | Промежуточные отчёты, заменены итоговым JSON кампании | 31 и 12 строк |
| `work/stage1033-secureboot-tools/keys/` | Лабораторные сертификаты/ключи, подписанные EFI, OVMF variable store; только тестовые бинарные файлы, не код ОС | отдельная тестовая подпись |
| `work/stage1033-secureboot-tools/root/`, `debs/` | Распакованные OVMF/Secure Boot инструменты из пакетов Ubuntu для headless QEMU кампании | временные инструменты, не код ОС |
| `work/stage1033-secureboot-tools/control-center-before.json` | Снимок `show` для проверки карточки до записи этапа; PowerShell-консоль повредила часть Unicode, не использовать как машинное доказательство | 21 757 строк; 3 091 115 байт |
| `work/control-center/registry.sqlite3`, `offline-data.js`, `offline-state.js` | Реестр Control Center и его экспорт после записи события этапа в карточку | SQLite 2 990 080 байт; JS 1 строка каждый |

Исходники ядра и драйверов на этом этапе не менялись. Временный ключ находится только в `work/stage1033-secureboot-tools/keys/` и не входит в исходный код или production-образ.
