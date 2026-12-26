# Этап 428 — SAFE-04: верхние пределы геометрии syscall 49

Дата: 19 ноября 2026 года  
Статус: **принят Codex после CPL3/QEMU-проверки**; SAFE-04 остаётся открытым.

## Результат

Из CPL3 проверены три независимых превышения пределов syscall 49 при остальных допустимых полях:

- ширина 1282 при максимуме 1280;
- высота 802 при максимуме 800;
- площадь 1000×501 = 501 000 пикселей при пределе 500 000.

Каждый вызов вернул `IPC_BAD_MESSAGE`. Компонент проверил маркеры продолжения. Свежий QEMU screendump подтвердил, что уже выведенная поверхность не изменилась. Код ядра и ABI не менялись.

## Проверки

- `python -m py_compile tools/host/platform_check.py tools/host/qemu_acceptance.py` — PASS.
- `python tools/host/build.py --platform-case surface --out TEMP/stage428-syscall49-geometry-caps` — сборка PASS.
- `python tools/host/test_boot.py --build TEMP/stage428-syscall49-geometry-caps --timeout 60` — QEMU 11.1.0/q35/TCG/128 МиБ/1 CPU — PASS.
- faults=0; p_reap освободил 16 страниц, локальный ledger=17; остаточных ресурсов=0.
- Образ SHA-256 `c86d57b0c42853cb71d45f5a5eb4d1dd8018e3f49a217835c7cd7d5bec75210a`; EFI `4a23740bf5d828230b09b637f86404bdbd3ec36a5992dad41aa4d7d35c344f49`.
- `screen.png` — 3219 байт; `screen.ppm` — 3 072 016 байт. Все 76 артефактов сборки перечислены в `TEMP/stage428-syscall49-geometry-caps/artifact-inventory.csv`.
- Предэтапный Office Git snapshot `721e719c1af0a6a93495f7b18d9fc54774ad1f75`.

## Изменённые исходники

| Файл | Строк до → после | Добавлено / удалено | Назначение |
|---|---:|---:|---|
| `src/drivers/platform_surface.gsl` | 295 → 320 | +25 / −0 | CPL3-сценарии верхних пределов |
| `tools/host/platform_check.py` | 1773 → 1789 | +19 / −3 | Проверка маркеров и машинный отчёт |
| `tools/host/qemu_acceptance.py` | 2001 → 2001 | +1 / −1 | Расширено сообщение проверки кадра |

Проверена одна конфигурация CPL3/QEMU на одном CPU. Полный SAFE-04, K8 и SMP остаются открытыми.
