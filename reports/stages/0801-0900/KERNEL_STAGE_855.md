# Этап 855 — DEV-04: холодная активация QI в DMA reaper

**Результат:** PASS для native targeted, EFI build и headless Intel QEMU. DEV-04 остаётся частичным. Графическая среда не запускалась и не проверялась.

## Что изменено

В `dma_qi_квитанцию_владельца_reap_получить` статус постоянного QI runtime теперь читается после попытки bounded-активации. Так первый вызов может продолжить очистку после успешного cold start, а timeout или неопределённое состояние по-прежнему закрывает освобождение.

Профиль `vtd-dma-reaper` инициализирует kernel-owned QI ring/completion, но откладывает активацию до вызова общего `dma_владельца_очистить_перед_reap` helper. QEMU подтвердил создание буферов, первую активацию из этого cleanup path, аппаратный global QI WAIT и освобождение owner только после receipt. Native fixture отдельно проверяет, что `p_reap` удерживает владельца без receipt.

## Проверки

- `python -X utf8 -m unittest tests.kernel.test_platform.PlatformTests.test_common_objects_and_devices` — PASS, 1/1 за 20.201 с. Проверены native lifecycle и удержание владельца без receipt. Журнал: `stage855-native-test.log` (материал в рабочем архиве).
- `python tools/host/build.py --out TEMP/stage855-cold-reaper-final --platform-case network-pci-lease --platform-count 3 --iommu-test vtd-dma-reaper` — success. EFI 1 583 104 байта, образ 17 825 792 байта; SHA-256 EFI `db8f9eaec6b7d5052ce5d3a9739208b9464ebec828d7f54fda01f4549eafbd7a`, образа `417c9a9e6d7756443d3c0f6a6fa44a12aecdaca4e2e0d690fad1a048a4d97e3a`.
- `python tools/host/qemu_acceptance.py --build TEMP/stage855-cold-reaper-final --timeout 60 --iommu-profile intel --пропустить-приёмку-gup1` — PASS, exit 0. UART: `QI runtime buffers ready; first activation is deferred to DMA reaper`, bounded QI WAIT completed, global QI transaction completed, `DMA REAPER QI ACCEPTANCE PASS`. Журнал: `stage855-qemu-markers.log` (материал в рабочем архиве); полный UART — `TEMP/stage855-cold-reaper-final/boot.log`.

## Границы результата

Сценарий доказывает cold activation QI runtime и cleanup helper с аппаратной WAIT-квитанцией на Intel q35/TCG, одном CPU и `TE=0`. QEMU-профиль вызывает общий helper напрямую; он не моделирует смерть работающего CPL3-приложения через полный production `p_reap`. Native fixture проверяет сам `p_reap` gate. Реальная DMA-передача, Bus Master, физические NIC/IOMMU, SMP, K8-регрессия и графика не проверялись; DEV-04 открыт.

Предэтапный Office Git snapshot: `fde89b63596235c25cef11ebf7cf9672d461e8b5` (`backup/stage-snapshots`).

## Файлы этапа

Изменённые исходники и документы (число строк `+/-` относительно предэтапного snapshot):

| Файл | Назначение | `+/-` строк | Строк после этапа |
|---|---|---:|---:|
| `src/kernel/core/platform_dma.gsl` | Чтение QI runtime status после bounded activation | +3 / -1 | 3117 |
| `src/kernel/core/platform_acceptance.gsl` | QEMU профиль с холодной QI активацией | +2 / -2 | 1985 |
| `CHANGELOG.md` | История этапов 855 и 854 в хронологическом порядке | +10 / -5 | 5435 |
| `docs/roadmap/KERNEL_ROADMAP.md` | Актуальная точка дорожной карты | +2 / -1 | 254 |
| `docs/roadmap/KERNEL_CHECKLIST.md` | Отметка этапа 855; DEV-04 оставлен частичным | +2 / -1 | 1026 |

Созданные текстовые отчёты и доказательства:

| Файл | Назначение | Строк |
|---|---|---:|
| `docs/stages/KERNEL_STAGE_855.md` | Отчёт этапа | 50 |
| `docs/reports/control-center/DEV-04-QI-COLD-REAPER-855.md` | Результат для карточки Control Center | 5 |
| `work/stage855-native-test.log` | Команда и итог native targeted теста | 4 |
| `work/stage855-qemu-markers.log` | Выбранные строки UART-доказательства | 5 |
| `work/stage855-office-backup.log` | SHA и ветка предэтапного Office snapshot | 5 |
| `stage855-artifact-inventory.md` (материал в рабочем архиве) | Полный инвентарь 63 сборочных/QEMU артефактов, размеры и число строк текстовых файлов | 71 |
| `TEMP/stage855-cold-reaper-final/build-report.json` | Манифест сборки | 242 |
| `TEMP/stage855-cold-reaper-final/boot.log` | Полный UART-журнал headless QEMU | 239 |
| `TEMP/stage855-cold-reaper-final/boot-report.json` | Отчёт загрузки QEMU | 573 |
| `TEMP/stage855-cold-reaper-final/platform-report.json` | Отчёт PCI/IOMMU платформенного профиля | 50 |

Бинарные EFI/disk/QEMU-файлы перечислены в полном инвентаре с размером в байтах; для них число строк неприменимо. QEMU harness автоматически создал `screen.png`/`screen.ppm`; изображения не открывались и не оценивались.
