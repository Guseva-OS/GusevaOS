# Этап 429 — SAFE-04: включённые границы геометрии syscall 49

Дата: 19 ноября 2026 года  
Статус: **принят Codex после адресной QEMU-проверки**; SAFE-04 остаётся открытым.

## Результат

Проверено, что три допустимые граничные формы проходят проверку геометрии и доходят до проверки пользовательского адреса источника:

- максимальная ширина 1280 при высоте 2;
- максимальная высота 800 при ширине 624;
- ровно 500 000 пикселей: 1000×500.

Для всех трёх описателей задан заведомо недопустимый адрес пикселей `35433480192`. Результат `IPC_BAD_POINTER` вместо `IPC_BAD_MESSAGE` подтверждает, что геометрия принята, а отказ произошёл на проверке адреса до чтения или GOP. QEMU screendump подтвердил неизменность прежней поверхности.

## Проверки

- `python -m py_compile tools/host/platform_check.py tools/host/qemu_acceptance.py` — PASS.
- `python tools/host/build.py --platform-case surface --out TEMP/stage429-syscall49-geometry-legal-edges` — сборка PASS.
- `python tools/host/test_boot.py --build TEMP/stage429-syscall49-geometry-legal-edges --timeout 60` — QEMU 11.1.0/q35/TCG/128 МиБ/1 CPU — PASS.
- Все три допустимые геометрии дали `IPC_BAD_POINTER_AFTER_GEOMETRY`; кадр сохранился, компонент продолжил работу; faults=0, p_reap=17 страниц, ledger=18, остаточных ресурсов=0.
- Образ SHA-256 `3cb43fda97a633e3b2fb9232d7816bef1224ba6fa96da803553f5997b9be9803`; EFI `aeca38b10040d1c12e8f11c6d338749ca32f2c9c8a9b1e03119d9c8caf785a56`.
- `screen.png` — 3219 байт; `screen.ppm` — 3 072 016 байт. Полный перечень 76 артефактов сборки — `TEMP/stage429-syscall49-geometry-legal-edges/artifact-inventory.csv`.
- Предэтапный Office Git snapshot `f42cb05dae7fea9173d6c91f3cd57bd2f38a37dc`.

## Изменённые исходники

| Файл | Строк до → после | Добавлено / удалено | Назначение |
|---|---:|---:|---|
| `src/drivers/platform_surface.gsl` | 320 → 348 | +28 / −0 | CPL3-проверки включённых границ |
| `tools/host/platform_check.py` | 1789 → 1806 | +20 / −3 | Проверка результатов и машинный отчёт |
| `tools/host/qemu_acceptance.py` | 2001 → 2001 | +1 / −1 | Уточнено сообщение о сохранности кадра |

Профиль ограничен одним компонентом и одним CPU. Полный SAFE-04, K8 и SMP остаются открытыми.
