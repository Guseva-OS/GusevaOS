# Этап 1035 — SAFE-09: доверие встроенному каталогу GUP1

**Статус: частичный PASS; SAFE-09 и критерий 4 открыты.** Повторно проверен актуальный EFI из текущих исходников: Secure Boot удостоверяет весь подписанный EFI-контейнер, который включает системные GUP1. Доверенный контейнер загрузил актуальное ядро; неизвестный издатель и изменение встроенного GUP1 после подписи отвергнуты до входа в UEFI-код. Отдельная подпись GUP1 и runtime package-store/update по-прежнему не реализованы.

Предэтапный Office snapshot: `5c5877d10a7c68874d138885fb66cac678eef0f0` (`office/backup/stage-snapshots`). Активная карточка: `guseva-kernel-stage-1035`. Каноническая рабочая папка: `<корень проекта>`. Физический тестовый ПК недоступен.

## Что проверено

- Свежая сборка `python tools/host/build.py --out TEMP/stage1035-secureboot-current`: `build_status=success`; EFI SHA-256 `dbcbfb9afdbb125ea7206159be8b6538e5e82a2d1dbe2fe04b428b3b55a8a022`; образ SHA-256 `3fd0431858e40f0915ae36dc22bd3fc61a4468f3a4e3804651ccce9d688fe643`.
- Из свежего `app1.gup` найден единственный встроенный экземпляр в EFI по смещению `1 443 168`; изменялся ровно байт внутри этого payload, уже после подписи доверенным тестовым сертификатом.
- QEMU 11.1.0, `q35/TCG`, `qemu64`, headless, Secure Boot включён, PK/KEK/db в отдельной копии OVMF variables. При 256 МиБ результаты: доверенный EFI — `KERNEL: ready`; неизвестный signer — явный firmware `Access Denied`, UEFI-код гостя не начат; изменённый после подписи встроенный GUP1 — firmware `Access Denied`, UEFI-код гостя не начат; изменённый внешний `BOOT.MAN` при доверенном EFI — `BOOT: FAILED` до `ExitBootServices` и `KERNEL: ready`.
- Дополнительно наблюдался `Out of Resources` при загрузке свежего подписанного EFI в Secure Boot OVMF с 128 МиБ; при 256 МиБ тот же доверенный образ загрузился. Для этого Secure Boot профиля в отчёте используется 256 МиБ. Это наблюдение не переносится на стандартный OVMF: текущий неподписанный образ дошёл до `KERNEL: ready` при 128 МиБ.
- Все четыре проверенных профиля сохранены в `TEMP/stage1035-secureboot-current/secureboot-current-campaign.json`; результат кампании — `PASS`, 4/4.

## Архитектурный вывод и границы

Для текущего встроенного каталога доказана цепочка: тестовый Secure Boot trust database → подпись PE EFI → байты включённых GUP1 → публикация каталога при запуске. Это аутентификация **контейнера, содержащего GUP1**, а не самостоятельная подпись каждого пакета. В текущем runtime нет system package store, который можно обновить из CPL3; syscall 68 остаётся путём недоверенного GUP1-кандидата с `requested_rights=0` и не публикует его в системный каталог.

Этап не реализует подписанный runtime update manifest, публикацию новой active generation, атомарное переключение хранилища, проверку rollback, production trust key provisioning или физическую приёмку. Поэтому критерий 4 SAFE-09 остаётся частичным. Не вводилась самодельная криптография и не выдавался SHA/FNV checksum за подпись. Перед расширением кода нужен отдельный дизайн и механизм системного обновления; отсутствие отдельного физического ПК эту работу не блокирует.

## Артефакты этапа

| Файл | Назначение |
|---|---|
| `docs/stages/KERNEL_STAGE_1035.md` | Этапный отчёт, текущая версия 38 строк; предыдущий черновик был 22 строки. |
| `docs/reports/control-center/SAFE-09-GUP1-AUTH-1035.md` | Карточка результата, 11 строк. |
| `TEMP/stage1035-secureboot-current/run_case.py` | Один ограниченный headless QEMU профиль; 94 строки. |
| `TEMP/stage1035-secureboot-current/prepare_fixtures.py` | Подписание EFI тестовыми ключами, формирование четырёх FAT16 фикстур и постподписная модификация GUP1; 77 строк. |
| `TEMP/stage1035-secureboot-current/run_campaign.py` | Сверка OVMF trust database, запуск 4 профилей и проверка требуемых маркеров; 94 строки. |
| `TEMP/stage1035-secureboot-current/build-report.json`, `fixtures.json`, `secureboot-current-campaign.json` | Provenance свежей сборки и отчёты фикстур/кампании; соответственно 272, 38 и 313 строк. |
| `TEMP/stage1035-secureboot-current/{trusted-current,unknown-signer-current,post-sign-package-tamper-current,trusted-manifest-tamper-current}-{debug,serial,stderr}.log` | Первичные журналы QEMU: соответственно 68/2/0, 0/2/0, 0/2/0 и 15/2/0 строк. |
| `TEMP/stage1035-secureboot-current/{trusted-current,unknown-signer-current,post-sign-package-tamper-current,trusted-manifest-tamper-current}.img` | Четыре QEMU boot фикстуры; каждая 17 825 792 байта. |
| `TEMP/stage1035-secureboot-current/BOOTX64*.EFI` и остальные файлы каталога сборки | Свежие PE и встроенные пакеты, производные `.obj/.gup`, generated C и лабораторные варианты EFI. `kernel.generated.c` — 202 026 строк; образ не содержит production-ключей. Полный состав и размеры приведены в `build-report.json` и в самом каталоге. |

Обновлённые документы проекта: `FILE_SERVICE_CONTRACT.md` — 168 строк, заменён абзац границы SAFE-09/4 (1 строка на 1 строку); `KERNEL_ROADMAP.md` — 819 строк, обновлена строка последней проверенной точки; `KERNEL_CHECKLIST.md` — 2379 строк, обновлена запись 1035; `CHANGELOG.md` — 13 213 строк, заменено описание результата 1035 без переписывания исторических записей. История локального Control Center и карточки AgentTerra дополнены результатом и ссылками; новые задачи не создавались.
| `docs/reports/control-center/SAFE-09-GUP1-AUTH-1035.md` | Краткий результат для истории Control Center. |

**Вывод:** текущая встроенная система каталогов защищена Secure Boot на уровне подписанного EFI-образа в подтверждённом профиле. Это не закрывает runtime установку и обновление системных пакетов; этап 1035 остаётся в работе по этой части.
