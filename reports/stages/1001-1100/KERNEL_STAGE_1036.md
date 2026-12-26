# Этап 1036 — SAFE-09: состояние Secure Boot в UEFI handoff

**Статус: ограниченный UP/QEMU PASS; SAFE-09 остаётся открыт.** UEFI до `ExitBootServices` читает стандартную переменную `SecureBoot` через `RuntimeServices.GetVariable` и передаёт в `kernel_entry` отдельный код состояния: `0` — неизвестно/некорректно, `1` — отключено, `2` — включено. Ядро журналирует только полученное состояние.

Предэтапный Office snapshot: `09079898cafbe9343464ebee2678c09e1ec30640` (`office/backup/stage-snapshots`). Продолжена карточка `SAFE-09-FS01-950`. Каноническая папка — `<корень проекта>`; физический тестовый ПК недоступен.

## Результаты

- Финальная сборка после выравнивания ABI кадра `python tools/host/build.py --out TEMP/stage1036-secureboot-state`: `build_status=success`; EFI SHA-256 `4e5550bd59cc247cb164e8b973edf6372f438a08bf6874bb85ef6953fcedaebd`; образ SHA-256 `caff85574e474a402957077dea9abaecaf470e1166cb5f829dae614f64d1735d`.
- Под Secure-Boot-capable OVMF с test PK/KEK/db и `SecureBootEnable=1`: kernel получил значение enabled и достиг `KERNEL: ready`.
- Под той же Secure-Boot-capable OVMF с переменными без включённого Secure Boot: kernel получил значение disabled и достиг `KERNEL: ready`.
- Под стандартной OVMF без доступной переменной SecureBoot: kernel сообщил unavailable/invalid и достиг `KERNEL: ready`.
- Повторная текущая Secure Boot кампания: 4/4 PASS — доверенный EFI загружен; неизвестный signer и post-sign tamper EFI отклонены прошивкой; изменённый внешний BOOT.MAN отвергнут до `ExitBootServices`.
- Все прогоны — QEMU 11.1, q35/TCG, один CPU, headless, 256 МиБ. Ни один запуск не использовал физическое оборудование.

## Ограничения

Переданное значение — диагностическое сообщение прошивки, а не самостоятельное доказательство подписи пакета и не kernel-enforced policy. Оно не меняет права запуска, не добавляет подпись GUP1, trust-anchor provisioning, системное хранилище обновлений, переключение active generation или rollback. Поэтому SAFE-09 и критерий 4 остаются открытыми. Состояние `unavailable` намеренно не интерпретируется как выключенное или включённое.

## Файлы этапа

| Файл | Изменение / назначение |
|---|---|
| `src/boot/uefi/x86_64/uefi_entry.S` | +49/-1 строка относительно предэтапного snapshot: чтение UEFI variable, три состояния и передача аргумента ядру. |
| `src/kernel/core/kernel.gsl` | +12/-0 строк относительно snapshot: диагностическая запись состояния в загрузочный журнал. |
| `docs/stages/KERNEL_STAGE_1036.md` | Новый отчёт этапа; 35 строк. |
| `docs/reports/control-center/SAFE-09-SECUREBOOT-STATE-1036.md` | Краткая запись результата для карточки; 9 строк. |
| `TEMP/stage1036-secureboot-state/prepare_fixtures.py` | Подпись текущей сборки и создание Secure Boot QEMU образов; 77 строк. |
| `TEMP/stage1036-secureboot-state/run_case.py` | Изолированный headless QEMU запуск; 94 строки. |
| `TEMP/stage1036-secureboot-state/run_campaign.py` | Единый воспроизводимый запуск четырёх Secure Boot и трёх state-профилей; 139 строк. |
| `TEMP/stage1036-secureboot-state/secureboot-state-handoff.json` | Машинный итог: подпись EFI 4/4 и переменные enabled/disabled/unavailable 3/3; 68 строк. |
| `TEMP/stage1036-secureboot-state/build-report.json`, `fixtures.json`, `secureboot-current-campaign.json` | Сведения о сборке, фикстурах и семи QEMU профилях; 272, 38 и 147 строк. |
| `TEMP/stage1036-secureboot-state/*-debug.log`, `*-serial.log`, `*-stderr.log`, `*.img` и build outputs | Первичные журналы, четыре FAT/QEMU fixtures и свежие артефакты сборки; каждый `.img` — 17 825 792 байта. |

Обновлены записи журнала и плана: `CHANGELOG.md` (+6/-0 строк), `KERNEL_ROADMAP.md` (+1/-1), `KERNEL_CHECKLIST.md` (+1/-0) и строка критерия 4 в `FILE_SERVICE_CONTRACT.md` (одна строка заменена). Проверка `git diff --check` для исходников и документов этапа прошла.
