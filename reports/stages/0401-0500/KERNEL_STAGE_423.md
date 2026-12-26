# Этап 423 — SAFE-04: PTE-граница описателя syscall 49

Статус: принят Codex по поручению пользователя после проверки свежей сборки и QEMU. SAFE-04 остаётся открытым.

## Цель

Убедиться, что syscall 49 целиком проверяет пятисловный (40-байтовый) пользовательский описатель до чтения и не допускает частичного чтения через отсутствующую PTE.

## Реализация и результат

- CPL3-компонент создал две страницы резерва, отображая только первую.
- Первые четыре слова описателя размещены с адреса `reserve + 4064` в конце доступной страницы; последние 8 байт описателя находятся в следующей незамапленной PTE.
- syscall 49 вернул `IPC_BAD_POINTER`; CPL3-компонент записал контрольную метку и продолжил выполнение.
- QEMU screendump подтвердил неизменность ранее показанного пикселя и чёрный цвет целевой области `(700,300)..(701,301)`: отказ не изменил framebuffer.
- Компонент завершился штатно; faults=0, остаточных ресурсов нет.

## Проверка

```powershell
python -m py_compile tools/host/platform_check.py tools/host/qemu_acceptance.py
python tools/host/build.py --platform-case surface --out TEMP/stage423-syscall49-descriptor-pte-hole
python tools/host/test_boot.py --build TEMP/stage423-syscall49-descriptor-pte-hole --timeout 60
```

- Свежая сборка и QEMU 11.1.0/q35/TCG/128 МиБ/1 CPU — PASS; экран 1280×800.
- `safe04_syscall49_descriptor_pte_hole`: граница описателя пересекла отсутствующую PTE на 8 байт; результат `IPC_BAD_POINTER`, контрольная метка присутствует.
- Host-проверка screendump отдельно проверила целевые пиксели вызова; предшествующая поверхность также осталась неизменной.
- faults=0; 16 страниц отражены в `p_reap`, 17 записей локального журнала включают дополнительное явное освобождение; остаточных ресурсов — 0.
- Образ SHA-256 `9fca2522c8f63dd0fdc242c292ed2aae9e09287d20ce8538822d8a6c6dd20873`; EFI SHA-256 `d6bbebe8861c8391a02386057139346800b02ee7b1b2f05592a2a64baa636610`.
- Размер образа — 17 825 792 байта; EFI — 1 158 656 байт.
- Предэтапный резерв Office Git: `f3bd648` (`refs/heads/backup/stage-snapshots`).

## Границы

Проверен один восьмибайтовый разрыв описателя на границе PTE в одном CPL3/QEMU-профиле на одном CPU. Остальные смещения и syscall, полный SAFE-04, K8, SMP и реальное оборудование этим этапом не приняты.

## Файлы этапа

| Файл | Назначение | Строк после изменения |
|---|---|---:|
| `src/drivers/platform_surface.gsl` | CPL3-сценарий описателя через отсутствующую PTE | 252 |
| `tools/host/platform_check.py` | точная проверка результата, продолжения и очистки | 1724 |
| `tools/host/qemu_acceptance.py` | проверка экрана, включая целевой регион | 1999 |
| `docs/stages/KERNEL_STAGE_423.md` | полный отчёт этапа | 50 |
| `docs/reports/control-center/SAFE-04-SYSCALL49-DESCRIPTOR-PTE-HOLE-423.md` | карточка Центра разработки | 17 |
| `docs/roadmap/KERNEL_CHECKLIST.md` | актуальный подтверждённый результат и границы | 272 |
| `docs/roadmap/KERNEL_ROADMAP.md` | текущая точка проекта | 315 |
| `CHANGELOG.md` | журнал изменений | 2649 |

Артефакты: `TEMP/stage423-syscall49-descriptor-pte-hole/` (`boot-report.json`, `platform-report.json`, `screen.png`, `guseva-p0.img`, `BOOTX64.EFI`).
