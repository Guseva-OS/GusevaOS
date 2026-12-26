# Этап 892 — DEV-04: контрольная K8-регрессия после E1000 IPv4/UDP ingress

**Дата:** 30 ноября 2026 года  
**Статус:** PASS для compiler/kernel/integration suites и трёх стандартных Intel q35/TCG загрузок. Родительская карточка DEV-04 остаётся в работе.  
**Предэтапный Office Git snapshot:** `05fc7708b25d50652d8ee8ba93130f1667e79147` (`892 — DEV-04: K8-регрессия после E1000 IPv4/UDP ingress`).

## Цель и объём

Проверить общую регрессию актуального проекта после изменений E1000 RX, поддерживаемого IPv4/UDP ingress и доставки в CPL3 listener этапов 889–891. Выполнены полные host suites компилятора, ядра и интеграции; затем собран один свежий стандартный рабочий образ и трижды запущен с тем же дисковым fingerprint в Intel q35/TCG.

## Результаты host suites

| Набор | Команда | Результат |
|---|---|---:|
| Compiler | `python -m unittest discover -s tests/compiler -p "test_*.py" -v` | PASS, 40/40, 33.815 с |
| Kernel | `python -m unittest discover -s tests/kernel -p "test_*.py" -v` | PASS, 166/166, 526.159 с |
| Integration | `python -m unittest discover -s tests/integration -p "test_*.py" -v` | PASS, 26/26, 0.102 с |

## Свежая стандартная сборка и гостевые запуски

```powershell
python tools/host/build.py --out TEMP/stage892-k8-regression/desktop-build
python tools/host/qemu_acceptance.py --build TEMP/stage892-k8-regression/desktop-build --iommu-profile intel --timeout 60
```

| Проверка | Результат |
|---|---|
| Стандартная EFI-сборка | PASS; 9 компонентов; `build_status=success` |
| QEMU | PASS, 3/3; QEMU 11.1.0, q35/TCG, 128 MiB, 1 vCPU |
| Один и тот же образ во всех запусках | SHA-256 `f17adf8e1a54800954e7a3e6ab9463100ec080da1f3b8e58f23c4b78a7837422` |
| Guest startup | READY, тестовый пакет передан/проверен/исполнен, код пакета 7301 во всех запусках |
| Компоненты и ввод | Supervisor и candidate живы; мышь READY; mouse event доставлен во всех запусках |
| Экран | Первый кадр виден; захват 1280×800 во всех запусках |
| Intel IOMMU | DMAR discovery PASS; `discovery_only=true`, remapping не включался |

Журналы и отчёты запусков сохранены раздельно в `TEMP/stage892-k8-regression/qemu-01/`, `qemu-02/`, `qemu-03/`; host suite logs лежат рядом с ними в `TEMP/stage892-k8-regression/`. Хэш образа проверен до и после трёх запусков и не изменился.

## Вывод и границы

Этап подтверждает, что после E1000 IPv4/UDP ingress не обнаружено регрессий в трёх host suites и стандартном однопроцессорном QEMU старте. Отдельная целевая гостевая проверка NET-891 остаётся доказательством маршрута RX DMA → syscall 90 → UDP endpoint → CPL3 syscall 84. Стандартный K8 профиль не заменяет повтор этого специального сценария на каждом изменении, реальную LAN/физическую NIC с VT-d, SMP или финальную hardware acceptance. DEV-04 и UI-09 не закрываются этим этапом.

## Файлы этапа

Исходники ядра на этом этапе не менялись: этап был регрессионной проверкой. Созданы отчёты и тестовые артефакты; приведённые ниже строки — полная длина текстовых файлов на момент записи, а не изменённый diff.

| Файл | Назначение | Строк |
|---|---|
| `docs/stages/KERNEL_STAGE_892.md` | Этот подробный отчёт | 46 |
| `docs/reports/control-center/DEV-04-K8-REGRESSION-892.md` | История этапа для Control Center | 20 |
| `docs/roadmap/KERNEL_CHECKLIST.md` | Принятый этап 892; DEV-04 остаётся открытым | 993 |
| `docs/roadmap/KERNEL_ROADMAP.md` | Текущая проверенная точка | 219 |
| `CHANGELOG.md` | Журнал этапа | 3 997 |
| `TEMP/stage892-k8-regression/compiler-tests.log` | Журнал 40 compiler tests | 204 |
| `TEMP/stage892-k8-regression/kernel-tests.log` | Журнал 166 kernel tests | 252 |
| `TEMP/stage892-k8-regression/integration-tests.log` | Журнал 26 integration tests | 29 |
| `TEMP/stage892-k8-regression/qemu-01/host-acceptance.log` | Первый QEMU отчёт | 584 |
| `TEMP/stage892-k8-regression/qemu-02/host-acceptance.log` | Второй QEMU отчёт | 584 |
| `TEMP/stage892-k8-regression/qemu-03/host-acceptance.log` | Третий QEMU отчёт | 585 |
| `TEMP/stage892-k8-regression/` | 109 файлов всего, включая сборочные бинарные артефакты, экраны и журналы; TEMP не входит в Office Git snapshot | — |

Следующий Git snapshot создаётся перед началом следующего этапа.
