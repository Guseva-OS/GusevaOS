# Этап 859 — DEV-04: owner-bound teardown для EDU requester

**Статус этапа: PASS. DEV-04 остаётся в работе.** Графический стенд не запускался; приёмка была headless через QEMU/UART.

## Задача и изменение

Предыдущие сценарии разносили активную EDU DMA и production DMA-owner teardown по отдельным профилям. Добавлен `vtd-dma-edu-owner` (mode48), который создаёт QEMU EDU на BDF `00:04.0`, выделяет CPL3-владельца, регистрирует requester domain с этим owner, строит VT-d контекст и проводит тот же компонент через production `p_end → p_reap`. QI WAIT подтверждается контроллером до освобождения DMA-domain и слота компонента. Существующая E1000 lease/MMIO проверка UI-09-744/747 сохранена.

Это связывает EDU requester/domain с lifecycle владельца. Профиль оставляет `TE=0` и Bus Master выключенным, поэтому реальной передачи DMA-данных устройства нет; active DMA-интеграция остаётся следующим незавершённым критерием DEV-04.

## Проверки

- `python -m py_compile tools/host/build_impl.py tools/host/qemu_acceptance.py src/kernel/arch/x86_64/platform_codegen.py` — PASS.
- `python -X utf8 -m unittest tests.kernel.test_platform.PlatformTests.test_common_objects_and_devices` — PASS, 1/1.
- Build success: EFI 1 588 736 байт, SHA-256 `892c60e8aef5b377614af2355d60b5723eab0190fd2aa10eac4dc5aa288a6322`; disk image 17 825 792 байта, SHA-256 `d86059cb2aee27be14bd265866725d8b770d50c2c322e48699f99d3f09934816`.
- Intel q35/TCG, 128 МиБ, 1 CPU headless QEMU acceptance — PASS. UART подтвердил `DMA REAPER EDU OWNER PASS`, аппаратный QI WAIT, освобождение owner/domain и сохранение UI-09-744/747 результатов.
- Control Center revision обновлена; карточка `DEV-04-660` остаётся `progress`, к истории прикреплён отчёт этапа.

## Границы

Тест подтверждает BDF `00:04.0` → CPL3 owner → production teardown в одном гостевом сценарии. Он не включает VT-d translation, Bus Master или передачу данных EDU; физический NIC/IOMMU, SMP и полная K8-регрессия не проверялись. Поэтому DEV-04 частичный и остаётся открытым.

Предэтапный Office Git snapshot: `2ea7afd53f185bc03dda0b9044251aa5bfc422e4` (`office/backup/stage-snapshots`).

## Файлы

Количество строк после этапа:

| Изменённый файл | Назначение | Строк |
|---|---|---:|
| `src/kernel/core/platform_acceptance.gsl` | Mode48 requester `00:04.0` и owner-bound reaper | 2 032 |
| `src/kernel/arch/x86_64/platform_codegen.py` | Табличные BSS-адреса для mode48 | 4 688 |
| `src/boot/uefi/x86_64/uefi_entry.S` | Передача root/context/page-root для mode48 | 1 957 |
| `tools/host/build_impl.py` | CLI/profile mode48 | 811 |
| `tools/host/qemu_acceptance.py` | Создание EDU, marker contract и точная диагностика порядка маркеров | 6 223 |
| `CHANGELOG.md` | Запись этапа 859 | 3 721 |
| `docs/roadmap/KERNEL_ROADMAP.md` | Текущая точка 859 | 179 |
| `docs/roadmap/KERNEL_CHECKLIST.md` | Принятый этап и открытый критерий active DMA | 955 |

Созданные текстовые результаты и число строк:

| Файл | Назначение | Строк |
|---|---|---:|
| `docs/stages/KERNEL_STAGE_859.md` | Этот отчёт | 40 |
| `docs/reports/control-center/DEV-04-EDU-OWNER-REAPER-859.md` | История карточки | 6 |
| `work/stage859-native-test.log` | Native target | 18 |
| `work/stage859-edu-owner-build.log` | EFI build output | 242 |
| `work/stage859-edu-owner-qemu.log` | Headless QEMU acceptance JSON | 570 |
| `work/stage859-progress.log` | Активная задача | 4 |
| `work/stage859-office-backup.log` | Подтверждение snapshot | 5 |
| `work/stage859-control-center-stage.log` | История карточки, revision 2286 | 5 |
| `work/stage859-control-center-offline.log` | Обновление локальной CRM-панели | 1 |
| `work/control-center/offline-data.js` | Сгенерированное офлайн-состояние Control Center | 1 |

Каталог `TEMP/stage859-vtd-dma-edu-owner/` содержит 63 build/QEMU артефакта, всего 39 950 602 байта. Полный список бинарных и диагностических файлов хранится в каталоге сборки; экранные изображения не просматривались.
