# Этап 427 — SAFE-04: границы геометрии syscall 49

Дата: 19 ноября 2026 года  
Статус: **принят Codex после адресной QEMU-проверки**; SAFE-04 остаётся открытым.

## Цель и результат

Из CPL3 проверить три допустимых по типам, но недопустимых по геометрии описателя поверхности: ширина 0, высота 0 и чётный шаг строки 2050 при пределе 2048. Все три вызова syscall 49 вернули `IPC_BAD_MESSAGE`; компонент проверил маркеры продолжения. Свежий QEMU screendump сохранил ранее выведенные контрольные пиксели.

Ядро не менялось: этап проверяет уже установленную валидацию геометрии до чтения пикселей и записи в GOP. ABI не менялся.

## Приёмка

- `python -m py_compile tools/host/platform_check.py tools/host/qemu_acceptance.py` — PASS.
- `python tools/host/build.py --platform-case surface --out TEMP/stage427-syscall49-geometry-bounds` — сборка PASS.
- `python tools/host/test_boot.py --build TEMP/stage427-syscall49-geometry-bounds --timeout 60` — QEMU 11.1.0, q35/TCG, 128 МиБ, 1 CPU — PASS.
- Нулевая ширина, нулевая высота и шаг 2050 отклонены как `IPC_BAD_MESSAGE`; кадр сохранён, компонент продолжил работу; faults=0, p_reap=16 страниц, ledger=17, остаточных ресурсов=0.
- SHA-256 образа `ab66d40e8e14bb16e26e268c2bbdb8a02276004cfd532e8b2fb0667e37938855`; EFI `9b1d791adfb92b3a65be539684ad63dab500d7f97aa59c73fe3466ba823b803e`.
- `screen.png` — 3219 байт; исходный `screen.ppm` — 3 072 016 байт. Все 76 результатов сборки перечислены в `TEMP/stage427-syscall49-geometry-bounds/artifact-inventory.csv`.
- Предэтапный снимок Office Git: `aa98f17608b9b42867c46f4d1373af56278a3d9f`.

## Изменённые исходники

| Файл | Строк до → после | Добавлено / удалено | Назначение |
|---|---:|---:|---|
| `src/drivers/platform_surface.gsl` | 275 → 295 | +20 / −0 | Три CPL3-проверки границ |
| `tools/host/platform_check.py` | 1758 → 1773 | +18 / −3 | Проверка результатов и машинный отчёт |
| `tools/host/qemu_acceptance.py` | 2001 → 2001 | +1 / −1 | Метка отказной геометрии в проверке кадра |

Проверена одна конфигурация CPL3/QEMU на одном CPU. Полный SAFE-04, K8 и SMP этим этапом не закрываются.
