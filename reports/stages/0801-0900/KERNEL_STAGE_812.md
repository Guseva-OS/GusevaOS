# Этап 812 — повторная полная GUP1-приёмка на базовом desktop build

**Результат:** стандартный путь загрузки пакета и запуска CPL3-компонента подтверждён три раза. Исходники ядра не менялись; это verification-only этап. DEV-04 остаётся в работе.

## Предэтапный резерв

- Office snapshot: `ee43ddf67fc2c7438f7d77d1b758580cbe7c1a05`, ветка `office/backup/stage-snapshots`.

## Проверка

- Сборка `python tools/host/build.py --out work/stage812-gup1-ack/baseline --platform-case рабочий-стол --platform-count 9` — `build_status=success`.
- Образ SHA-256 `48a4f5ac3e449fcb1ec8088675c9c6aad50ca01f418287788f577fe9b92c5749`; обычный desktop profile, без `iommu_test`.
- Три headless запуска `python tools/host/qemu_acceptance.py --build work/stage812-gup1-ack/baseline --timeout 60 --ram 128` на этом неизменном образе — PASS 3/3, QEMU 11.1.0, q35/TCG, 128 MiB.
- Каждый прогон: UART package 10 560 байт, frame 10 592 байта, echo 10 592; guest READY/validation/execution — true; exit code `7301`. Package lifecycle: supervisor 65544 жив, CPL3 candidate 65546 жив, route 62000 активен на candidate, `outstanding_ipc=0`, `observer_issues=[]`.
- Экран/скриншоты не открывались и визуально не оценивались.

## Разбор прежнего `799980`

На этапе 811 `799980` был получен при запуске default GUP1 upload поверх IOMMU test image с `iommu_test=vtd-context-gsl-device-tlb-active-map`, SHA-256 `034929d7c78e1708e9a33a254d7c4d9fa0fdfc34bf5fc69f84e37c7e2173e4ad`. Значение действительно кодирует IPC timeout, но исходный тест смешивал две независимые acceptance-процедуры. На обычном desktop build отказ не воспроизвёлся 3 раза. Не делаю вывода о причине поведения смешанного профиля; его приёмка остаётся открытой и отдельно не требуется для базового GUP1 результата.

## Границы и дальнейшая работа

Этап подтверждает базовую загрузку и запуск пакета в стандартном однопроцессорном QEMU desktop-профиле. Он не доказывает совместный GUP1 + IOMMU fault-injection прогон, физическое оборудование или полную K8-регрессию. DEV-04 остаётся частичным: следующий пункт — интеграция production QI runtime и дальнейшая безопасная приёмка DMA.

## Файлы и объём

| Файл | Строк сейчас | Изменение от snapshot | Назначение |
|---|---:|---:|---|
| `docs/stages/KERNEL_STAGE_812.md` | 37 | +37/−0 | Отчёт этапа |
| `docs/reports/control-center/DEV-04-GUP1-BASELINE-812.md` | 11 | +11/−0 | Сводка карточки |
| `docs/stages/KERNEL_STAGE_811.md` | 32 | +1/−1 | Уточнение источника старого timeout |
| `docs/roadmap/KERNEL_CHECKLIST.md` | 979 | +3/−2 | Текущая точка и запись этапа |
| `docs/roadmap/KERNEL_ROADMAP.md` | 229 | +1/−1 | Текущая точка roadmap |
| `CHANGELOG.md` | 5163 | +7/−0 | Запись этапа |
| `work/stage812-gup1-ack/stage812-artifact-inventory.md` | 104 | новый | Инвентаризация 98 build/QEMU файлов |

Новые QEMU/build-артефакты — 98 файлов; для каждого inventory указывает размер, число строк текстовых файлов и SHA-256. Исходники ядра и тестовые исходники не менялись. Реестр Control Center получил запись `stage` с привязкой к отчёту и остался в статусе `progress`. Графические кадры не просматривались.
