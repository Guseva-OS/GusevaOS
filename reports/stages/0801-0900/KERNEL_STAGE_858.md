# Этап 858 — DEV-04: fail-closed DMA reaper при потере QI base

**Статус этапа: PASS. DEV-04 остаётся в работе.** Работа выполнена headless; демо-стенд и графический экран не запускались.

## Задача

Проверить поведение production `p_end → p_reap`, если уже завершённый CPL3-владелец DMA-domain теряет доступ к сохранённой VT-d QI base. При невозможности безопасно подтвердить инвалидирование ядро не должно освобождать слот компонента, его поколение или DMA-domain.

## Изменение

Добавлен отдельный QEMU-профиль `vtd-dma-reaper-no-base` (mode 47). Он регистрирует и активирует owner-bound domain, сохраняет проверенную QI base, устанавливает в kernel state ноль, затем выполняет `p_end` и production `p_reap`. Профиль проверяет, что owner остаётся завершённым в том же слоте/поколении, а DMA-domain остаётся в карантине. После восстановления прежней проверенной base повторный `p_reap` должен освободить слот с увеличением поколения и удалить domain. Обычный успешный `vtd-dma-reaper` (mode 46) оставлен отдельным позитивным контролем.

Mode 47 добавлен в передачу UEFI root/context/page-root таблиц, CLI сборки и правила UART acceptance. Условие startup сохраняет отложенную активацию общего QI runtime, как и для mode46.

## Результат и проверки

- `python -m py_compile tools/host/build_impl.py tools/host/qemu_acceptance.py src/kernel/arch/x86_64/platform_codegen.py` — PASS.
- `python -X utf8 -m unittest tests.kernel.test_platform.PlatformTests.test_common_objects_and_devices` — PASS, 1/1; QI runtime, active preflight, reaper lifecycle и общие platform-инварианты прошли.
- Сборка `vtd-dma-reaper-no-base` — success; EFI 1 588 224 байта, SHA-256 `817f4cec4e3b2ee3dd3f445c4ab163fcafc7ab7e038de3066976f622fb13de4d`; disk image 17 825 792 байта.
- Mode47: Intel q35/TCG, 128 МиБ, 1 CPU, headless QEMU — PASS. UART выдал `DMA REAPER FAIL-CLOSED PASS: missing QI base kept owner slot and domain pinned`; затем общий platform acceptance завершился и ядро остановилось штатно.
- Позитивный mode46 собран и повторно прошёл тот же headless QEMU acceptance: подтверждён аппаратный QI WAIT и очистка owner slot/domain.
- Control Center: карточка `DEV-04-660` осталась `progress`; добавлены история этапа и ссылка на отчёт. Локальные офлайн-данные Control Center обновлены до revision 2284.

## Границы результата

Профиль проверяет fail-closed ветвь kernel state и последующее восстановление повторного cleanup. Он не симулирует физическое исчезновение VT-d устройства, отказ MMIO при работающем контроллере или гонку с аппаратным DMA. `TE=0`; активная передача данных устройством, Bus Master, физический NIC/IOMMU, SMP и полная K8-регрессия не проверялись. EDU DMA и `p_end → p_reap` того же владельца ещё не сведены в один сценарий. Поэтому DEV-04 не закрывается.

Предэтапный Office snapshot: `724fb30510bb7aaad87fd8ab9dfd541a746cc251` в `office/backup/stage-snapshots`.

## Файлы и учёт

Размеры ниже — количество строк после этапа.

| Изменённый файл | Назначение | Строк |
|---|---|---:|
| `src/kernel/core/platform_dma.gsl` | Проверка отсутствующей QI base, сохранение карантинного владельца и повторная очистка после восстановления base | 3 095 |
| `src/kernel/core/platform_acceptance.gsl` | Гостевой mode47 и fail-closed UART-маркер | 2 028 |
| `src/kernel/arch/x86_64/platform_codegen.py` | Экспорт таблиц VT-d для mode47 | 4 688 |
| `src/boot/uefi/x86_64/uefi_entry.S` | Передача адресов таблиц в kernel test profile | 1 957 |
| `tools/host/build_impl.py` | CLI-режим и номер mode47 | 810 |
| `tools/host/qemu_acceptance.py` | Профиль Intel и ожидаемый результат fail-closed | 6 212 |
| `CHANGELOG.md` | Запись этапа 858 | 3 718 |
| `docs/roadmap/KERNEL_ROADMAP.md` | Текущая точка и история этапов | 178 |
| `docs/roadmap/KERNEL_CHECKLIST.md` | Чек-лист и актуальный статус DEV-04 | 953 |

| Созданный отчёт/журнал | Содержание | Строк |
|---|---|---:|
| `docs/stages/KERNEL_STAGE_858.md` | Этот отчёт | 43 |
| `docs/reports/control-center/DEV-04-REAPER-FAIL-CLOSED-858.md` | История и доказательство для карточки | 9 |
| `work/stage858-reaper-no-base-build.log` | Сборка mode47 | 242 |
| `work/stage858-reaper-no-base-qemu.log` | Headless QEMU mode47 acceptance | 567 |
| `work/stage858-reaper-positive-build.log` | Сборка mode46 regression | 242 |
| `work/stage858-reaper-positive-qemu.log` | Headless QEMU mode46 acceptance | 568 |
| `work/stage858-control-center-stage.log` | Краткая запись revision 2284 | 5 |
| `work/stage858-control-center-offline.log` | Обновление локальной CRM-панели | 1 |
| `work/stage858-office-backup.log` | Подтверждение предэтапного Office snapshot | 6 |
| `work/control-center/offline-data.js` | Сгенерированное офлайн-состояние CRM | 1 |

Каждый из двух каталогов `TEMP/stage858-vtd-reaper-no-base/` и `TEMP/stage858-vtd-reaper-positive/` содержит по 63 build/QEMU артефакта. Размеры каталогов — 39 927 813 и 39 928 066 байт соответственно; временные build-output не перечисляются построчно.
