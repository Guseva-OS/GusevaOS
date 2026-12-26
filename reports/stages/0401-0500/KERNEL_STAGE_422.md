# Этап 422 — SAFE-04: переполнение диапазона описателя syscall 49

Статус: принят Codex по поручению пользователя после проверки свежего CPL3/QEMU-сценария. SAFE-04 остаётся открытым.

## Цель

Проверить, что 40-байтовый диапазон пользовательского описателя syscall 49 не переполняет адресное пространство `u64` и что ядро отказывает до чтения описателя.

## Реализация и результат

- CPL3-компонент вызвал syscall 49 с выровненным адресом `18446744073709551608` (`U64_MAX - 7`), для которого прибавление 40 переполняется.
- Ядро вернуло `IPC_BAD_POINTER`; компонент продолжил работу и записал контрольную метку.
- QEMU screendump подтвердил, что оранжевый пиксель ранее показанной поверхности сохранился. Переполнение не дошло до чтения циклически обёрнутого адреса и не изменило framebuffer.
- Host-приёмка подтвердила штатное завершение, faults=0 и отсутствие остаточных ресурсов.

## Проверка

```powershell
python -m py_compile tools/host/platform_check.py tools/host/qemu_acceptance.py
python tools/host/build.py --platform-case surface --out TEMP/stage422-syscall49-descriptor-overflow
python tools/host/test_boot.py --build TEMP/stage422-syscall49-descriptor-overflow --timeout 60
```

- Свежая сборка и QEMU 11.1.0/q35/TCG/128 МиБ/1 CPU — PASS; экран 1280×800.
- `safe04_syscall49_descriptor_overflow`: указатель `U64_MAX-7`, длина 40, отказ `IPC_BAD_POINTER`, пиксель сохранён, компонент продолжил работу.
- faults=0; `p_reap` вернул 16 страниц, 17 записей локального журнала включают дополнительное явное освобождение; остаточных ресурсов — 0.
- Образ SHA-256 `44f47a22e90d5ad0d30013c3d13b34c199b7a4c9c18fdaffe2c320d41605bd01`; EFI SHA-256 `1d26488aeafe60ba0e2e098437266cd3cd08bb9b57a18227301c6f220893988b`.
- Размер образа — 17 825 792 байта; EFI — 1 158 144 байта.
- Предэтапный резерв Office Git: `a468c66` (`refs/heads/backup/stage-snapshots`).

## Границы

Проверен один выровненный адрес описателя с переполняющимся концом диапазона в одном CPL3/QEMU-профиле на одном CPU. Другие смещения, все syscall, полный SAFE-04, K8, SMP и реальное оборудование этим этапом не приняты.

## Файлы этапа

| Файл | Назначение | Строк после изменения |
|---|---|---:|
| `src/drivers/platform_surface.gsl` | CPL3-проверка переполнения описателя | 242 |
| `tools/host/platform_check.py` | точная проверка кода отказа, продолжения и очистки | 1712 |
| `tools/host/qemu_acceptance.py` | проверка framebuffer-пикселя и screendump | 1994 |
| `docs/stages/KERNEL_STAGE_422.md` | полный отчёт этапа | 48 |
| `docs/reports/control-center/SAFE-04-SYSCALL49-DESCRIPTOR-OVERFLOW-422.md` | карточка Центра разработки | 18 |
| `docs/roadmap/KERNEL_CHECKLIST.md` | текущий подтверждённый результат и границы | 272 |
| `docs/roadmap/KERNEL_ROADMAP.md` | текущая точка проекта | 315 |
| `CHANGELOG.md` | история изменений | 2644 |

Артефакты: `TEMP/stage422-syscall49-descriptor-overflow/` (`boot-report.json`, `platform-report.json`, `screen.png`, `guseva-p0.img`, `BOOTX64.EFI`).
