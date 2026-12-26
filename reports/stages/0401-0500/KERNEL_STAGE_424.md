# Этап 424 — SAFE-04: невыровненный описатель syscall 49

Статус: принят Codex по поручению пользователя после проверки свежей сборки и QEMU. SAFE-04 остаётся открытым.

## Цель и результат

Проверить обязательное выравнивание пользовательского описателя поверхности. CPL3-компонент передал syscall 49 адрес `описатель+1`: он лежит в доступной User PTE, но не выровнен на 8 байт. Ядро вернуло `IPC_BAD_POINTER`; компонент записал контрольную метку и продолжил работу. QEMU screendump подтвердил, что целевая область `(700,300)..(701,301)` осталась чёрной, а ранее нарисованная поверхность сохранилась.

## Проверка

```powershell
python -m py_compile tools/host/platform_check.py tools/host/qemu_acceptance.py
python tools/host/build.py --platform-case surface --out TEMP/stage424-syscall49-unaligned-descriptor
python tools/host/test_boot.py --build TEMP/stage424-syscall49-unaligned-descriptor --timeout 60
```

- Свежая сборка и QEMU 11.1.0/q35/TCG/128 МиБ/1 CPU — PASS; экран 1280×800.
- `safe04_syscall49_unaligned_descriptor`: результат `IPC_BAD_POINTER`, контрольная метка присутствует, QEMU-проверка target region пройдена.
- faults=0; 16 страниц отражены в `p_reap`, 17 записей локального журнала включают дополнительное явное освобождение; остаточных capabilities, IPC-запросов, device leases, object references и ресурсов компонента — 0.
- Образ SHA-256 `e52c9ebe8eec1679347b3846ec4e2f6c0f3fd128ae3c6e47415cd97b1a6b536c`; EFI SHA-256 `dfa5f152f94f4f2370a9254a6211b1a529a5aa7a44730fce9ada535e56189624`.
- Размер образа — 17 825 792 байта; EFI — 1 158 656 байт.
- Предэтапный резерв Office Git: `1736689` (`refs/heads/backup/stage-snapshots`).

## Границы

Проверен один случай нарушения выравнивания в одном CPL3/QEMU-профиле на одном CPU. Полный SAFE-04, K8, SMP, остальные syscall и реальное оборудование этим этапом не приняты.

## Файлы этапа

| Файл | Назначение | Строк после изменения |
|---|---|---:|
| `src/drivers/platform_surface.gsl` | CPL3-сценарий невыровненного описателя | 258 |
| `tools/host/platform_check.py` | точный результат, продолжение и очистка | 1736 |
| `tools/host/qemu_acceptance.py` | screen-check целевого региона | 2000 |
| `docs/stages/KERNEL_STAGE_424.md` | полный отчёт этапа | 41 |
| `docs/reports/control-center/SAFE-04-SYSCALL49-UNALIGNED-DESCRIPTOR-424.md` | карточка Центра разработки | 15 |
| `docs/roadmap/KERNEL_CHECKLIST.md` | текущий подтверждённый результат и границы | 272 |
| `docs/roadmap/KERNEL_ROADMAP.md` | текущая точка проекта | 315 |
| `CHANGELOG.md` | журнал изменений | 2654 |

Артефакты: `TEMP/stage424-syscall49-unaligned-descriptor/` (`boot-report.json`, `platform-report.json`, `screen.png`, `guseva-p0.img`, `BOOTX64.EFI`).
