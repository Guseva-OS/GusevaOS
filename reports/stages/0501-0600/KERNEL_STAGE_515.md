# Этап 515 — SAFE-05: syscall 63 копирует вектор аргументов через границу страниц

**Дата:** 21 ноября 2026 года  
**Результат:** PASS для CPL3/QEMU-профиля; SAFE-05 остаётся в работе.  
**Предэтапный Office Git backup:** `51c69eb20cda45ad3a66611fd8b46a24b93cc239`.

## Сценарий

COMP-06 резервирует две смежные пользовательские страницы syscall 45 и отображает каждую по отдельному адресу syscall 35. Четырёхсловный вектор аргументов начинается по адресу `reserve + 4080`: первые два слова находятся в первой странице, ещё два — во второй. Syscall 63 получает обычный дескриптор с указателем на этот вектор. Дочерний CPL3-компонент сравнивает все четыре значения и возвращает код `44601` только при точном совпадении; родитель проверяет результат ожидания, повторное ожидание и устаревшее поколение ID. Затем обе страницы освобождаются syscall 36, а виртуальный резерв — syscall 46.

## Результат и проверка

```powershell
python -X utf8 tools/host/build.py --out TEMP/stage515-safe05-syscall63-cross-page --platform-case component-run-args-wait
python -X utf8 tools/host/test_boot.py --build TEMP/stage515-safe05-syscall63-cross-page --timeout 90
```

QEMU 11.1, q35/TCG, 128 МиБ, 1 CPU — PASS. Два запуска всего, 38 страниц возвращено, contained faults и остаточные capabilities/requests/device leases/object references — 0. Образ SHA-256: `0449c2a635a811146b57af31835ad09f7737490f545f1a55b4fc3ddf35ebdb14`; EFI SHA-256: `844686f8497f9425dd42662467f32953a54360221912098453702afda186c25c`.

## Границы

Этап подтверждает сквозное копирование аргументов syscall 63 через PTE-границу (16 байт в каждой странице) и освобождение временного резерва. Сам 40-байтовый дескриптор в этом сценарии границу не пересекает. Не проверены RO/NX PTE, конкурентное изменение отображения, SMP, другие syscall и полный SAFE-05/K8.

## Файлы

- `src/drivers/platform_worker.gsl` — резерв двух страниц, сквозной аргументный буфер и cleanup; **+21/−0 строк** относительно резерва.
- `docs/stages/KERNEL_STAGE_515.md` — полный отчёт (**31 строка**).
- `docs/reports/control-center/SAFE-05-SYSCALL63-CROSS-PAGE-515.md` — сводка карточки (**9 строк**).
- `docs/roadmap/KERNEL_CHECKLIST.md`, `docs/roadmap/KERNEL_ROADMAP.md`, `CHANGELOG.md` — актуальная точка и ссылка на результат.

Артефакты сборки и QEMU: `TEMP/stage515-safe05-syscall63-cross-page/`. Демо-стенд и графическая оболочка не менялись.
