# Этап 486 — SAFE-04: повторное поколение Port lease и syscall 21/22

**Статус: принят Codex по целевому QEMU acceptance.** Этап проверяет отзыв старого handle, повторную выдачу того же диагностического Port-ресурса, успешный I/O через новый handle и отзыв нового handle после освобождения. SAFE-04 остаётся открытым.

## Изменение

В `src/drivers/platform_device.gsl` сценарий профиля `ожидание-многих` освобождает исходный diagnostic lease порта 233, проверяет повторный stale-release, получает lease того же ресурса заново и проверяет syscall 21/22. По старому поколению чтение и запись должны вернуть `IPC_DENIED`; по новому поколению чтение возвращает байт, запись возвращает 0; после освобождения новый handle получает `IPC_DENIED` на обоих syscall.

Первый QEMU-прогон выявил ошибку самого теста: handle обычного диапазона Port использовался для диагностического адреса 233. Исправлена цель проверки — повторно выдаётся diagnostic Port resource 3, действительно покрывающий этот адрес. Реализация ядра и ABI не менялись.

## Проверка

- Предэтапный Office Git backup: commit `e1af44b9834eccd055c498deeb6a372fad501085`, ветка `backup/stage-snapshots`, метка `486 — поколение Port lease и syscalls 21/22`.
- Свежая сборка: `python -X utf8 tools/host/build.py --out TEMP/stage486-port-stale-generation --platform-case ожидание-многих` — PASS.
- Целевой запуск: `python -X utf8 tests/kernel/test_boot.py --build TEMP/stage486-port-stale-generation --timeout 60` — PASS, QEMU 11.1/q35/TCG/128 МиБ/1 CPU.
- CPL3 assertions 275–285 прошли; debugcon подтвердил маркер `SAFE04_PORT297` и повторный OUT байта `.`. QEMU отчёт: 2 компонента, 40 возвращённых страниц, faults=0, остаточные capabilities/IPC requests/device leases/object references=0; IRQ events/acks=1/1.
- Образ SHA-256 `33c61e0342323c1997e709229c21909d8097af74d458e477f2188dfb04e163fe`; EFI `a95b0bf9f5d053eae48c45498394a9ad34276068c9a35aa34e02feb93ec30d57`.
- `boot.log`: `5bfd85b33c09b6053d7888f99c9ce1cdc1482783bc87053e796c20fe23e3a799`; `platform-report.json`: `ab69788264b466932eda88b9d5b9e75007b7aef4b4e32c13ecfcd38dc28e9a55`; `boot-report.json`: `5377acb3db8e82b7b645c920fc7c03f504a262038890b2bbfe932277b61961ad`.

## Ограничения

Проверен один целевой профиль на одном CPU. Полная K8-регрессия, SMP, все сценарии устройств и полный SAFE-04 этим этапом не закрыты.

## Файлы этапа

| Файл | Назначение | Строки |
| --- | --- | ---: |
| `src/drivers/platform_device.gsl` | CPL3-проверка поколения Port handle | 659 |
| `docs/stages/KERNEL_STAGE_486.md` | Отчёт этапа | 35 |
| `docs/reports/control-center/SAFE-04-PORT-GENERATION-REUSE-486.md` | Отчёт Центра разработки | 21 |
| `CHANGELOG.md` | Запись результата | +5 |
| `docs/roadmap/KERNEL_ROADMAP.md` | Текущая точка этапа | +1 |
| `docs/roadmap/KERNEL_CHECKLIST.md` | Текущая точка и история SAFE-04 | +2 |

Артефакты сборки и QEMU: `TEMP/stage486-port-stale-generation/`.
