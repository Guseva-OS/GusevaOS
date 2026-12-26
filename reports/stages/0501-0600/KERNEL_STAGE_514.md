# Этап 514 — SAFE-05: гостевые отказы syscall 63 на пользовательских буферах

**Дата:** 21 ноября 2026 года  
**Результат:** PASS для адресного CPL3/QEMU-сценария; SAFE-05 остаётся в работе.  
**Предэтапный Office Git backup:** `4221aaf4cf1b64a92bc91b3c5d66a86f34c42cd6`.

## Что проверено

В CPL3-профиль COMP-06 добавлены четыре отказных вызова syscall 63 с полномочием запуска: адрес дескриптора и адрес вектора аргументов за пределами user range, а также два адреса внутри user range с удалёнными PTE. PTE-hole адреса получены отдельными syscall 35 и 36: сначала выделена динамическая страница, затем освобождена, после чего тот же виртуальный адрес использован как буфер. Все четыре вызова обязаны вернуть `IPC_BAD_POINTER`. После отказов профиль восстанавливает корректный адрес аргументов, запускает дочерний компонент штатно, сверяет его четыре аргумента, ожидает код завершения `44601` и выполняет проверки повторного ожидания/поколения ID. QEMU приёмка завершилась PASS: `spawned=2` (исходный тест и один успешный потомок), 35 страниц возвращены, faults и остаточные capabilities/requests/device leases/object references — 0. Это подтверждает, что два отказа не создали лишних процессов и не сломали последующий запуск.

## Проверка

```powershell
python -X utf8 tools/host/build.py --out TEMP/stage514-safe05-syscall63-bad-user-buffer --platform-case component-run-args-wait
python -X utf8 tools/host/test_boot.py --build TEMP/stage514-safe05-syscall63-bad-user-buffer --timeout 90
```

QEMU 11.1, q35/TCG, 128 МиБ, 1 CPU. `boot-report.json`: `result=PASS`. Образ SHA-256: `ce45eb4cf2f06c2da2d10690163b1887dcc08430e11a723026cbada7e99b03c3`; EFI SHA-256: `c56626de6c32c9e3875aaeb7e25f26e795b5f0856507f9ad653aa925d83b8395`.

## Границы результата

Проверены адреса за пределами пользовательского диапазона. Этот профиль не проверяет unmapped PTE внутри допустимого диапазона, границу двух страниц, read-only/NX страницы, конкурентное изменение PTE, SMP, остальные публичные syscall или полный SAFE-05/K8.

## Файлы

- `src/drivers/platform_worker.gsl` — две гостевые проверки syscall 63 и восстановление корректного адреса перед позитивным запуском; **+18/−1 строка** относительно резерва.
- `docs/stages/KERNEL_STAGE_514.md` — полный отчёт (**31 строка**).
- `docs/reports/control-center/SAFE-05-SYSCALL63-BAD-BUFFERS-514.md` — отчёт карточки (**10 строк**).
- `docs/roadmap/KERNEL_CHECKLIST.md`, `docs/roadmap/KERNEL_ROADMAP.md`, `CHANGELOG.md` — текущая точка и ссылки на результат.

Артефакты сборки и QEMU находятся в `TEMP/stage514-safe05-syscall63-bad-user-buffer/`. Графическая оболочка и образ демо-стенда не менялись.
