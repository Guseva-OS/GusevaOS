# Этап 856 — DEV-04: гостевой lifecycle `p_end → p_reap` для DMA-владельца

**Результат:** PASS для адресного нативного теста, EFI-сборки и headless Intel QEMU профиля. DEV-04 остаётся частичным. Демостенд и GUI не запускались.

## Изменение

Профиль `vtd-dma-reaper` теперь создаёт временный CPL3-компонент штатным allocator/commit путём, регистрирует DMA-domain за его реальным generation-bound ID и проводит владельца через `p_end` и production `p_reap`. Reaper выполняет bounded cold activation QI, ждёт аппаратную WAIT-квитанцию, затем освобождает слот компонента и домен. Приёмка сверяет увеличение поколения повторно использованного слота, пустой слот и устаревший descriptor DMA-domain.

Host acceptance отдельно ожидает изменённую нумерацию первого следующего компонента для этого специального профиля; прочие UI-09-744 проверки и их значения остаются прежними.

## Проверки

- `python -X utf8 -m unittest tests.kernel.test_platform.PlatformTests.test_common_objects_and_devices` — PASS, 1/1 за 20.372 с. Проверены platform lifecycle, QI runtime gates и reaper receipt.
- `python tools/host/build.py --out TEMP/stage856-qemu-reaper --platform-case network-pci-lease --platform-count 3 --iommu-test vtd-dma-reaper` — `build_status=success`; EFI 1 584 640 байт, disk image 17 825 792 байта; EFI SHA-256 `d1f597c9426493ad6324c83eab9e0b768b0e50f818112f0b6619adaa9a37b485`, image SHA-256 `a7cf69024aee38444d9111a408c2679362857a3e1d2dad3a3858e4578b09e4d1`.
- `python tools/host/qemu_acceptance.py --build TEMP/stage856-qemu-reaper --timeout 60 --iommu-profile intel --пропустить-приёмку-gup1` — PASS, exit 0, q35/TCG, 128 MiB, 1 CPU. UART подтвердил cold QI activation, WAIT receipt, `p_end`/`p_reap` cleanup, а также независимый UI-09-744 CPL3 lease/MMIO сценарий. Отчёт: `stage856-qemu-report.json` (материал в рабочем архиве); UART: `boot.log` (материал в рабочем архиве).

## Границы

QEMU работает с `TE=0`: это проверяет production owner lifecycle и безопасное освобождение после QI WAIT, но не передачу DMA-данных устройством, Bus Master, физические NIC/IOMMU, SMP или K8-регрессию. Также не проверялись графическая композиция, рабочий стол и экранное качество. DEV-04 не закрыт.

Предэтапный Office Git snapshot: `801057a2c2d220f200fc8ebc0d2ddc3d1c68918c` (`office/backup/stage-snapshots`).

## Артефакты

Сборка и QEMU создали EFI/disk-образ, исходники/объекты, UART, отчёты, снимки экрана и диагностические бинарные файлы в `TEMP/stage856-qemu-reaper/`. Полный список и размеры — в `stage856-artifact-inventory.md` (материал в рабочем архиве). `screen.png` и `screen.ppm` harness сохранил автоматически; они не просматривались.

## Файлы этапа

Изменённые файлы: `+/-` строк относительно pre-stage snapshot; итоговый размер указан в строках.

| Файл | Назначение | `+/-` строк | Строк после этапа |
|---|---|---:|---:|
| `src/kernel/core/platform_dma.gsl` | Lifecycle acceptance: owner check, `p_end`, `p_reap`, generation/domain cleanup | +17 / -10 | 3124 |
| `src/kernel/core/platform_acceptance.gsl` | Гостевой тестовый компонент и registration в `vtd-dma-reaper` | +34 / -19 | 2000 |
| `tools/host/qemu_acceptance.py` | Точное ожидание generation reuse только в DMA-reaper профиле | +5 / -1 | 6287 |
| `CHANGELOG.md` | Запись этапа 856 | +6 / -0 | 5441 |
| `docs/roadmap/KERNEL_ROADMAP.md` | Текущая точка 856, прошлый этап 855 | +2 / -1 | 255 |
| `docs/roadmap/KERNEL_CHECKLIST.md` | Текущая точка и принятый критерий этапа | +2 / -1 | 1027 |

Созданные текстовые отчёты и журналы:

| Файл | Назначение | Строк |
|---|---|---:|
| `docs/stages/KERNEL_STAGE_856.md` | Этот отчёт этапа | 55 |
| `docs/reports/control-center/DEV-04-QI-REAPER-LIFECYCLE-856.md` | Краткое доказательство для карточки | 7 |
| `work/stage856-native-test.log` | Полный targeted native test output | 19 |
| `work/stage856-build.log` | Вывод сборки | 242 |
| `work/stage856-qemu-acceptance.log` | QEMU acceptance JSON | 568 |
| `work/stage856-office-backup.log` | SHA, branch и подтверждение Office push | 5 |
| `work/stage856-control-center-stage.log` | Краткая фиксация revision и активной карточки | 5 |
| `work/stage856-control-center-offline.log` | Подтверждение обновления офлайн-данных CRM | 1 |
| `work/control-center/offline-data.js` | Сгенерированные офлайн-данные карточек и истории CRM | 1 |
| `TEMP/stage856-qemu-reaper/stage856-artifact-inventory.md` | Состав и размеры 63 QEMU/build артефактов | 69 |

В каталоге сборки также лежат 63 файла, включая EFI/disk-образы, UART, отчёты и двоичные snapshots; точные размеры и типы указаны в полном inventory. Harness создал `screen.png` и `screen.ppm`, но GUI не запускался и изображения не просматривались.
