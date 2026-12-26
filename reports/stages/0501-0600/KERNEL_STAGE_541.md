# Этап 541 — SAFE-05: syscall 63 и динамический PTE-hole в descriptor запуска

**Дата:** 22 ноября 2026 года  
**Статус:** целевой CPL3/QEMU-профиль `surface` прошёл; SAFE-05 и карточка fuzz-harness остаются открытыми.  
**Предэтапный Office Git backup:** `aa18cd6b4e51701aa823de83d88952b93fc28262`, ветка `office/backup/stage-snapshots`.

## Архитектурное решение

**Какую проблему решаем?** Syscall 63 запускает пакет из доверенного каталога по 40-байтовому CPL3-descriptor. Предыдущий этап 516 проверял успешное чтение descriptor и вектора аргументов через границы отображённых PTE, но не отказ, если часть descriptor попадает в отсутствующую динамическую PTE.

**Почему выбран этот подход?** Descriptor начинается по `reserve+4064`: первые 8 байт находятся в mapped PTE, остальные 32 — в снятой. Проверяем `IPC_BAD_POINTER` и сохранность доступного sentinel. После remap передаём целый descriptor с `package_index=0`; `IPC_BAD_MESSAGE` показывает, что syscall скопировал всю структуру и дошёл до проверки каталога, при этом потомок не создаётся.

**С какими механизмами он связан?** Syscall 63 / `p_spawn_with_arguments`, полномочие `start_service`, динамический reserve и map/unmap (35/36), полный CPL3 copy-in, PTE-проверка, доверенный каталог запуска и очистка через `p_reap`.

**Что сломается, если убрать или изменить проверку?** Без проверки полного диапазона syscall может прочитать частичный descriptor, интерпретировать мусорные поля или начать запуск до отказа. Без контрольного вызова после remap нельзя отличить корректный отказ по PTE-hole от преждевременного отказа по полномочию или некорректной политике.

## Результат и проверки

- `python -X utf8 -m py_compile tools/host/platform_check.py tools/host/build_impl.py` — PASS.
- `python -X utf8 tools/host/build.py --out TEMP/stage541-safe05-syscall63-dynamic-descriptor-hole --platform-case surface` — PASS.
- `python -X utf8 tests/kernel/test_boot.py --build TEMP/stage541-safe05-syscall63-dynamic-descriptor-hole --timeout 180` — PASS.
- QEMU 11.1, q35/TCG, UEFI, 128 МиБ, 1 CPU; QEMU acceptance PASS, `cpu_halted=true`.
- Descriptor 40 байт по `reserve+4064`: 8 байт до границы PTE и 32 байта в отсутствующей странице; syscall 63 вернул `IPC_BAD_POINTER`, sentinel `6510615555426900570` сохранился.
- После remap полный descriptor с запрещённым индексом каталога вернул `IPC_BAD_MESSAGE`; `components=1`, `spawned=1`, `faults=0`.
- Освобождено 28 страниц, release ledger также 28; остаточные ресурсы компонента — 0.
- SHA-256 образа: `830a33d0692fd4ef37e03d39491ddda7a55c36e9092b01d70508226b2e308828`.

## Границы

Проверен один syscall в одном CPL3/QEMU-профиле на одном CPU. Успешное чтение descriptor/аргументов через границы PTE было подтверждено ранее этапом 516; текущий этап проверяет именно отказ на отсутствующей PTE. Это не подтверждает SMP, конкурентное изменение PTE, все syscall или полное завершение SAFE-05/K8. Интерактивная политика загрузки не менялась.

## Файлы и артефакты

Изменения исходников сравниваются с предэтапным snapshot `aa18cd6b4e51701aa823de83d88952b93fc28262`.

| Файл | Строк сейчас | Изменение | Назначение |
|---|---:|---:|---|
| `src/drivers/platform_surface.gsl` | 744 | +22 / −0 | CPL3-сценарий syscall 63: PTE-hole, сохранность префикса, remap и проверка каталога. |
| `tools/host/platform_check.py` | 3965 | +22 / −0 | Проверка результата syscall 63 и запись метрик в platform report. |
| `docs/stages/KERNEL_STAGE_541.md` | 48 | новый | Причина механизма, связи, результат и ограничения. |
| `docs/reports/control-center/SAFE-05-SYSCALL63-DYNAMIC-DESCRIPTOR-PTE-HOLE-541.md` | 7 | новый | Сводка для истории карточки Центра. |
| `docs/roadmap/KERNEL_CHECKLIST.md` | 815 | +3 / −1 | Обновлён пункт SAFE-05, текущая точка и реестр этапов. |
| `docs/roadmap/KERNEL_ROADMAP.md` | 1 | заменена строка | Последняя подтверждённая точка. |
| `CHANGELOG.md` | 3480 | +8 / −0 | Журнал результата и границ. |
| `TEMP/stage541-safe05-syscall63-dynamic-descriptor-hole/stage541-artifact-manifest.csv` | 76 | новый | Перечень 75 артефактов с размером и числом строк текстовых файлов. |
| `TEMP/stage541-safe05-syscall63-dynamic-descriptor-hole/` | 75 файлов | создано | QEMU/EFI образ и отчёты; полный список приведён в CSV. |

Ключевые артефакты: `build-report.json` (202 строки), `boot-report.json` (883), `platform-report.json` (421), `boot.log` (187), `guseva-p0.img` (17 825 792 байта), `BOOTX64.EFI` (1 311 744 байта), `screen.ppm` (3 072 016 байт).
