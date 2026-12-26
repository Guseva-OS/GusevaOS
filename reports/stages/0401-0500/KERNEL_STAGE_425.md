# Этап 425 — SAFE-04: крайние координаты syscall 49

Статус: принят Codex по поручению пользователя после проверки свежей сборки и QEMU. SAFE-04 остаётся открытым.

## Цель и результат

Проверить, что проверка координат экранной поверхности не пропускает экстремальные значения полей `x` и `y`. CPL3-компонент вызвал syscall 49 с валидным описателем и упакованными `x=U32_MAX`, `y=U32_MAX`. Ядро вернуло `IPC_DENIED`, не меняя экран; компонент продолжил работу и завершился штатно.

## Проверка

```powershell
python -m py_compile tools/host/platform_check.py tools/host/qemu_acceptance.py
python tools/host/build.py --platform-case surface --out TEMP/stage425-syscall49-u32-max-coordinates
python tools/host/test_boot.py --build TEMP/stage425-syscall49-u32-max-coordinates --timeout 60
```

- Свежая сборка и QEMU 11.1.0/q35/TCG/128 МиБ/1 CPU — PASS; QEMU screenshot 1280×800.
- `safe04_syscall49_u32_max_coordinates`: `x=4294967295`, `y=4294967295`, результат `IPC_DENIED`, компонент продолжил работу.
- faults=0; 16 страниц отражены в `p_reap`, 17 записей локального журнала включают дополнительное явное освобождение; остаточных capabilities, IPC-запросов, device leases, object references и ресурсов компонента — 0.
- Образ SHA-256 `75817606f3e56b6d9edd8a98bf089bd06c8b63c27dd7e5a2336e89171bc34bd9`; EFI SHA-256 `238bfc48d22b54c03b2b4dc950dae7793783c18716ad67ead06a42244c777e7b`.
- Размер образа — 17 825 792 байта; EFI — 1 158 656 байт.
- Предэтапный резерв Office Git: `4d15971` (`refs/heads/backup/stage-snapshots`).

## Границы

Проверен один экстремальный набор координат с валидным описателем в одном CPL3/QEMU-профиле на одном CPU. Полный SAFE-04, K8, SMP, остальные syscall и реальное оборудование этим этапом не приняты.

## Файлы этапа

| Файл | Назначение | Строк после изменения |
|---|---|---:|
| `src/drivers/platform_surface.gsl` | CPL3-сценарий `U32_MAX` для x/y | 263 |
| `tools/host/platform_check.py` | проверка точного отказа, продолжения и очистки | 1747 |
| `tools/host/qemu_acceptance.py` | действующая проверка пикселей и screenshot | 2000 |
| `docs/stages/KERNEL_STAGE_425.md` | полный отчёт этапа | 41 |
| `docs/reports/control-center/SAFE-04-SYSCALL49-U32-MAX-COORDINATES-425.md` | карточка Центра разработки | 17 |
| `docs/roadmap/KERNEL_CHECKLIST.md` | текущий подтверждённый результат и границы | 272 |
| `docs/roadmap/KERNEL_ROADMAP.md` | текущая точка проекта | 315 |
| `CHANGELOG.md` | журнал изменений | 2659 |

Артефакты: `TEMP/stage425-syscall49-u32-max-coordinates/` (`boot-report.json`, `platform-report.json`, `screen.png`, `guseva-p0.img`, `BOOTX64.EFI`).
