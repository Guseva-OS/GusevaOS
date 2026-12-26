# Этап 857 — DEV-04: совместная приёмка EDU QI и общего QI runtime

**Результат:** PASS для native target, EFI build и headless Intel QEMU. DEV-04 остаётся частичным. GUI не запускался.

## Дефект и исправление

QEMU `vtd-dma-edu-qi` ранее останавливался на первом QI checkpoint: общий startup уже включал QIES, а EDU acceptance отдельно настраивает и включает собственную статическую QI-очередь и требует холодное исходное состояние. Общий runtime не должен заранее менять этот hardware state.

`platform_acceptance_run` теперь оставляет QIES выключенным для режима 19 (legacy register invalidation) и откладывает общий runtime для режимов 21–24, которые сами управляют отдельной QI-очередью. Режим 20 по-прежнему получает общий активный QIES, нужный для проверки отказа legacy invalidation. Профиль 33 и DMA reaper 46 сохраняют прежнее поведение. Для остальных режимов инициализация общего runtime не изменилась.

Build CLI разрешает режимы EDU invalidation/QI с независимым `workers` acceptance. Так проверяется IOMMU/EDU в headless QEMU, без нерелевантного PS/2 acceptance и без конфликта BAR при одновременной регистрации E1000. Совместный `network-pci-lease + EDU` прогон менял BAR allocation E1000, поэтому PCI lease и EDU DMA принимаются отдельными профилями.

## Проверки

- `python -X utf8 -m unittest tests.kernel.test_platform.PlatformTests.test_common_objects_and_devices` — PASS, 1/1; сохранён лог `stage857-native-test.log` (материал в рабочем архиве).
- `python tools/host/build.py --out TEMP/stage857-vtd-edu-qI --platform-case workers --platform-count 3 --iommu-test vtd-dma-edu-qi` — success; EFI 1 635 328 байт, SHA-256 `aa12a8ab615a4d9eaf0e8258f47687f4580ed95f5df8bcdb70e3f570364d3e3b`; disk image 17 825 792 байта, SHA-256 `2a4c3cd882e70193bb6b528033506c711f02355c416bcfdb9be275a0ce8b3fd0`.
- `python tools/host/qemu_acceptance.py --build TEMP/stage857-vtd-edu-qI --timeout 60 --iommu-profile intel --пропустить-приёмку-gup1` — **PASS**, QEMU 11.1.0, q35/TCG, 128 МиБ, 1 CPU. Гость выполнил разрешённую EDU DMA-запись/чтение, завершил QI invalidation + WAIT, подтвердил блокировку записи в read-only IOVA и прошёл worker lifecycle. Полный отчёт: `boot-report.json` (материал в рабочем архиве), UART: `boot.log`.
- Отдельные `vtd-dma-edu-invalidate` (19), `vtd-dma-edu-qie-guard` (20) и `vtd-dma-edu-qi-iqe-partial` (24) — build success и QEMU PASS на q35/TCG/128 МиБ/1 CPU. Основной `vtd-dma-edu-qi` (21) прошёл тот же acceptance вместе с тремя workers. Это подтверждает, что режим 19 получает холодный QIES, mode 20 сохраняет QI guard, а режимы 21/24 запускают собственную очередь.
- Профили 19, 20, 21 и 24 проходили отдельно друг от друга; это набор целевых проверок порядка и отказов QI, а не доказательство всей серии режимов.
- Регрессия предыдущего `vtd-dma-reaper`: build success и QEMU PASS на q35/TCG/128 МиБ/1 CPU. Все профили работали headless, графический экран не открывался.

## Границы

EDU — тестовое QEMU-устройство. Этот этап проверяет активную изолированную DMA и самостоятельную QI acceptance, а также отдельно регрессирует owner-bound `p_end → p_reap`. Он **не** связывает EDU DMA domain с тем же CPL3 owner lifecycle в одном сценарии. Физические NIC/IOMMU, реальный компьютер, SMP и полная K8-регрессия не проверялись; DEV-04 остаётся открытым.

Предэтапный Office Git snapshot: `707eaa15fa7ec69df86779376eb69bd46799c69b` (`office/backup/stage-snapshots`).

## Изменённые файлы

Line-diff относительно pre-stage snapshot и число строк после этапа:

| Файл | Назначение | `+/-` строк | Строк после этапа |
|---|---|---:|---:|
| `src/kernel/core/platform_acceptance.gsl` | Не запускать общий QI runtime до отдельного EDU QI acceptance | +35 / -1 | 2034 |
| `tools/host/build_impl.py` | Разрешить отдельные EDU invalidation/QI профили с workers acceptance | +4 / -1 | 828 |
| `CHANGELOG.md` | История этапа 857 | +5 / -0 | 5446 |
| `docs/roadmap/KERNEL_ROADMAP.md` | Текущая точка 857 и предшествующая 856 | +2 / -1 | 256 |
| `docs/roadmap/KERNEL_CHECKLIST.md` | Приёмка этапа без закрытия DEV-04 | +2 / -1 | 1028 |

Созданные отчёты и журналы:

| Файл | Назначение | Строк |
|---|---|---:|
| `docs/stages/KERNEL_STAGE_857.md` | Этот отчёт | 64 |
| `docs/reports/control-center/DEV-04-EDU-QI-RUNTIME-ISOLATION-857.md` | История карточки | 7 |
| `work/stage857-native-test.log` | Native target | 19 |
| `work/stage857-edu-build.log` | Build EDU QI + workers | 242 |
| `work/stage857-edu-qemu.log` | EDU QEMU acceptance JSON | 537 |
| `work/stage857-reaper-build.log` | Regression build log | 242 |
| `work/stage857-reaper-qemu.log` | Reaper QEMU acceptance JSON | 569 |
| `work/stage857-mode-19-build.log` | Build legacy register invalidation profile | 242 |
| `work/stage857-mode-19-qemu.log` | QEMU mode 19 acceptance | 528 |
| `work/stage857-mode-20-build.log` | Build QIES guard profile | 242 |
| `work/stage857-mode-20-qemu.log` | QEMU mode 20 acceptance | 532 |
| `work/stage857-mode-24-build.log` | Build partial QI IQE profile | 242 |
| `work/stage857-mode-24-qemu.log` | QEMU mode 24 acceptance | 528 |
| `work/stage857-office-backup.log` | Предэтапный snapshot | 5 |
| `work/stage857-progress-full.log` | Фиксация active card/revision | 4 |
| `work/stage857-control-center-stage-full.log` | Прикреплённый результат этапа/ревизия CRM | 5 |
| `work/stage857-control-center-offline.log` | Обновление офлайн-данных CRM | 1 |
| `work/control-center/offline-data.js` | Сгенерированное состояние CRM и карточки этапов | 1 |
| `TEMP/stage857-vtd-edu-qI/stage857-artifact-inventory.md` | Инвентарь 507 build/QEMU файлов пяти профилей | 513 |

Точные размеры каждого generated artifact приведены в inventory. QEMU сохранил `screen.png`/`screen.ppm`; они не открывались и не оценивались.
