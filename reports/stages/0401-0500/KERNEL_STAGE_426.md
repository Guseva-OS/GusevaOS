# Этап 426 — SAFE-04: syscall 49 и read-only PTE

Дата: 19 ноября 2026 года  
Статус: **принят Codex после целевой QEMU-проверки**; SAFE-04 остаётся открытым.

## Цель

Проверить отказ syscall 49 при передаче пиксельного источника, размещённого в кодовой странице CPL3 `User+Present+RO+X`. Политика поверхности требует `User+RW+NX` для каждой страницы источника. Описатель остаётся в доступной странице данных. Ожидаемый результат — `IPC_BAD_POINTER` до чтения пикселей или изменения framebuffer.

## Реализация

- Профиль `surface` вызывает syscall 49 с пиксельным адресом `0x800000000` (начало CPL3-кода), валидной геометрией 2×2 и существующей областью экрана.
- Host-приёмка проверяет код отказа, marker продолжения компонента и сохранение контрольных пикселей по свежему QEMU screendump.
- Изменения ограничены тестовым компонентом и средствами приёмки; ABI и код ядра не менялись.

## Проверки и результат

- `python -m py_compile tools/host/platform_check.py tools/host/qemu_acceptance.py` — PASS.
- `python tools/host/build.py --platform-case surface --out TEMP/stage426-syscall49-readonly-pte` — сборка PASS.
- `python tools/host/test_boot.py --build TEMP/stage426-syscall49-readonly-pte --timeout 60` — QEMU PASS, QEMU 11.1.0, q35/TCG, 128 МиБ, 1 CPU.
- Syscall 49 вернул `IPC_BAD_POINTER`; существующий пиксель сохранился; компонент продолжил работу; faults=0; освобождено 16 страниц по p_reap, ledger освобождения=17 записей/страниц; остаточных ресурсов=0.
- Образ SHA-256: `bf825bb4a3101ae050d77920c8b53df75316eaea93663fe64664aa91089096b3`; EFI SHA-256: `c2aa77318964a819e64c610f53a0568755ac3cc5194515c676599ca8f6b966af`.
- Свежий кадр: `TEMP/stage426-syscall49-readonly-pte/screen.png` (3219 байт); исходный PPM — 3 072 016 байт. Полный перечень результатов сборки — `TEMP/stage426-syscall49-readonly-pte/artifact-inventory.csv`.
- Предэтапный снимок Office Git: `b22adcd08a46be9fda04bcaeff2ec4b01ef61f83`.

## Изменённые исходники

| Файл | Строк до → после | Добавлено / удалено | Назначение |
|---|---:|---:|---|
| `src/drivers/platform_surface.gsl` | 263 → 275 | +12 / −0 | CPL3-сценарий отказа для RO+X страницы |
| `tools/host/platform_check.py` | 1747 → 1758 | +15 / −4 | Проверка результата и запись метрик |
| `tools/host/qemu_acceptance.py` | 2000 → 2001 | +3 / −2 | Проверка сохранения контрольной поверхности |

## Ограничения

Это один CPL3-компонент и один CPU в целевом профиле `surface`. Этап подтверждает заданную политику PTE только для этого пути. Он не закрывает полный SAFE-04, K8-регрессию или SMP-поведение.
