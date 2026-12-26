# Этап 582 — SAFE-05: syscall 49 отклоняет исполняемую первую PTE

**Дата:** 22 ноября 2026 года  
**Статус:** PASS в целевом профиле QEMU `surface`; SAFE-05 остаётся открытым.

## Цель

Проверить симметричную границу предыдущего этапа: syscall 49 должен полностью проверить права источника пикселей, начиная с первой PTE диапазона. CPL3 передаёт 8 байт через границу страниц 506 и 507: первая PTE `Present+User+RO+X`, вторая `Present+User+RO+NX`. Ожидается `IPC_BAD_POINTER` до изменения framebuffer.

## Изменения

- В GSL acceptance-фикстуре выделены две смежные динамические страницы и установлены проверяемые права `RO+X` и `RO+NX`; ядро и syscall ABI не менялись.
- CPL3 сохраняет точный source VA `34361815036` и результат вызова; тестовые sentinel-пиксели заранее устанавливаются разрешённым syscall 42.
- Host-приёмка сверяет адрес, обе PTE, `IPC_BAD_POINTER` и отсутствие изменений пикселей по кадру QEMU.
- Первая сборка выявила дублированную GSL-ветку отказа, оставшуюся после вставки фикстуры. Удалена лишняя копия; после этого повторная сборка и QEMU-приёмка завершились успешно.

## Приёмка

- `py -m py_compile tools/host/platform_check.py tests/kernel/test_boot.py` — PASS.
- `py -X utf8 tools/host/build.py --out TEMP/stage582-safe05-first-pte-rox --platform-case surface` — PASS.
- `py -X utf8 tests/kernel/test_boot.py --build TEMP/stage582-safe05-first-pte-rox --timeout 50` — PASS; QEMU 11.1.0, q35/TCG, 128 МиБ, 1 CPU.
- Машинный отчёт `platform-report.json`: source VA `34361815036`; диапазон page 506 offset 4092 → page 507 offset 3; PTE `Present+User+RO+X` → `Present+User+RO+NX`; syscall49=`IPC_BAD_POINTER`; оба sentinel-пикселя неизменны.
- Итог QEMU: 35 страниц освобождены; faults=0; live capabilities, requests, device leases и object references — 0. Образ SHA-256: `5d5338bdf5479799faba1ec572972d5a47b2890222526270d0ca7adaea1fa99a`.
- Этап 581 с исправленной адресной фикстурой и сценарии регрессии syscall 37 / отсутствующей второй PTE включены в ту же QEMU-приёмку и остались PASS.

## Ограничения

Это один CPL3-компонент в UP/QEMU профиле. Проверка не доказывает SMP-безопасность, отсутствие конкурентного изменения PTE, полную K8-регрессию или безопасность всех буферов ядра. SAFE-05 не закрывается этим этапом. Проверенный образ находится в `TEMP/stage582-safe05-first-pte-rox`; он не является обновлением интерактивного демо-образа.

## Файлы

Предэтапная точка Office Git: `8601e31fe1da8154cd73d61b4b549aedf328fdc7` (`582 — SAFE-05 syscall49 cross-PTE executable first PTE denial`). Изменения исходников и документации в отчёте сравниваются с этим снимком. Состав и SHA-256 всех файлов целевой сборки перечислены в `TEMP/stage582-artifact-manifest.tsv`.

| Файл | Назначение / изменение | Строки или размер |
|---|---|---:|
| `src/kernel/core/platform_acceptance.gsl` | CPL3-приёмка: создание PTE 506–507 и права страниц | 1 783 строки; +22 / −0 |
| `src/drivers/platform_surface.gsl` | Настройка адреса, sentinel-пикселей и результата | 820 строк; +15 / −0 |
| `tools/host/platform_check.py` | Проверка точного VA и результата QEMU | 4 068 строк; +26 / −0 |
| `tests/kernel/test_boot.py` | Проверка sentinel-пикселей в кадре | 814 строк; +2 / −0 |
| `docs/roadmap/KERNEL_CHECKLIST.md` | Текущая точка и индекс этапов | 855 строк; +2 / −1 |
| `docs/roadmap/KERNEL_ROADMAP.md` | Текущий результат этапа | 1 строка; +1 / −1 |
| `CHANGELOG.md` | Запись результата этапа | 3 752 строки; +8 / −0 |
| `docs/stages/KERNEL_STAGE_582.md` | Отчёт этапа | 50 строк, создан |
| `docs/reports/control-center/SAFE-05-SYSCALL49-ROX-FIRST-PTE-CROSS-PTE-582.md` | Отчёт для истории карточки Control Center | 36 строк, создан |
| `TEMP/stage582-safe05-first-pte-rox/` | Целевая сборка и гостевые отчёты | 74 файла; 34 509 600 байт суммарно |
| `TEMP/stage582-build-r2.log`, `TEMP/stage582-qemu.log` | Журналы повторной сборки и QEMU | перечислены в manifest |
| `TEMP/stage582-artifact-manifest.tsv` | Инвентаризация локальных артефактов, размеров и SHA-256 | 83 строк, создан |
| `work/control-center/registry.sqlite3` и offline data | История существующей карточки и автономный вид CRM | локальные данные; без исходников ОС |

Подробный отчёт для карточки: SAFE-05 / этап 582 (материал в рабочем архиве).
