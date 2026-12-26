# Этап 516 — SAFE-05: descriptor и аргументы syscall 63 через PTE-границы

**Дата:** 21 ноября 2026 года  
**Результат:** PASS для целевого CPL3/QEMU-профиля; SAFE-05 остаётся в работе.  
**Предэтапный Office Git backup:** `2e56f6000d16adf55c5b1f6f1578e1c9e483c60b`.

## Сценарий

Профиль COMP-06 резервирует три смежные пользовательские страницы syscall 45 и отображает каждую отдельно syscall 35. Descriptor syscall 63 начинается за 16 байт до конца первой страницы, поэтому его 40 байт проходят через первую и вторую PTE. Указатель descriptor ведёт на четырёхсловный аргументный вектор, начинающийся за 16 байт до конца второй страницы и пересекающий границу второй/третьей PTE. Один syscall 63 должен безопасно скопировать обе структуры, запустить потомка и передать значения `11001`, `22002`, `33003` и ID родителя. Потомок возвращает `44601` только при точном совпадении; родитель проверяет ожидание, повторное ожидание и старое поколение ID. Затем все три страницы освобождаются syscall 36, а резерв снимается syscall 46.

## Результат и проверка

```powershell
python -X utf8 tools/host/build.py --out TEMP/stage516-safe05-syscall63-two-crossings --platform-case component-run-args-wait
python -X utf8 tools/host/test_boot.py --build TEMP/stage516-safe05-syscall63-two-crossings --timeout 90
```

QEMU 11.1, q35/TCG, 128 МиБ, 1 CPU — PASS. Всего два запуска, 39 страниц возвращено, contained faults и остаточные capabilities/requests/device leases/object references — 0. Образ SHA-256: `fd3447136b44c97194d3f9d14267b75f46be5a9a5afbe49e9d73cfe7b550c4f7`; EFI SHA-256: `0ab4ca18e59c7c3a844a42d4c92117cc0b492a469b85d8584c0eefa5dc644ec0`.

## Границы результата

Гостевой сценарий подтверждает чтение обеих структур через PTE-границы и освобождение динамических отображений. Он не проверяет RO/NX PTE, конкурентное изменение отображений, SMP, другие публичные syscall или полный SAFE-05/K8.

## Файлы

- `src/drivers/platform_worker.gsl` — трёхстраничный резерв; сквозные descriptor и argument vector; очистка третьей страницы; **+11/−6 строк** относительно резерва.
- `docs/stages/KERNEL_STAGE_516.md` — полный отчёт (**31 строка**).
- `docs/reports/control-center/SAFE-05-SYSCALL63-DESCRIPTOR-AND-ARGS-CROSS-PTE-516.md` — сводка карточки (**9 строк**).
- `docs/roadmap/KERNEL_CHECKLIST.md`, `docs/roadmap/KERNEL_ROADMAP.md`, `CHANGELOG.md` — актуальная точка и ссылка на результат.

Артефакты: `TEMP/stage516-safe05-syscall63-two-crossings/`. Графическая оболочка и демо-стенд не менялись.
