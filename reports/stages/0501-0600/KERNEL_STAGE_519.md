# Этап 519 — SAFE-05: native fuzz диапазона поверхности syscall 49

**Дата:** 21.11.2026
**Статус:** PASS в заявленной native-границе. SAFE-05 остаётся в работе.
**Резерв до этапа:** `3230d12a252827b229a12c1001bed3e5fe960f9d` — Office Git, `backup/stage-snapshots`.

## Результат

Тестовый harness экспортирует и вызывает фактический GSL-валидатор `диспетчер_страницы_поверхности_проверить`, используемый syscall 49. Проверяется двухстраничная поверхность, пересекающая границу PDE 0→1. В 256 воспроизводимых вариантах валидное отображение принято; RO, supervisor-only, executable, отсутствующая PTE, повреждённый reverse map и несовпадающая карта кадров отклонены. После каждого вызова карты PTE, reverse map и frame map остаются неизменными. Отдельно отвергнуты нулевой размер, адреса ниже и выше пользовательского окна и переполнение диапазона.

## Проверка и границы

- Команда: `python -X utf8 -m unittest tests.kernel.test_process_policy.ProcessPolicyTests.test_native_validation_and_cleanup -v`
- Результат: PASS, 31.947 с; GUP1, manifest/DAG и user-buffer наборы — по 4096 итераций, syscall 49 — 256 сценариев, syscall 47 — 256, IPC header copy-out — 256; cleanup PASS.
- Проверен native harness скомпилированного GSL, не гостевой syscall 49 в QEMU. Не проверены конкурентное изменение PTE, повторный вход и SMP.
- Исходники ядра и ABI не изменялись. SAFE-05 не закрыт.

## Файлы этапа

- `tests/kernel/test_process_policy.py` — native harness: относительно резерва +46 / −1 строка.
- `docs/stages/KERNEL_STAGE_519.md` — этот отчёт, 17 строк.
- `docs/reports/control-center/SAFE-05-SYSCALL49-SURFACE-FUZZ-519.md` — запись результата в Центр, 6 строк.
- `docs/roadmap/KERNEL_CHECKLIST.md` — текущая точка SAFE-05 и ссылка на этап, +2 / −2 строки.
- `CHANGELOG.md` — запись этапа и границ проверки, +4 / −0 строк.
