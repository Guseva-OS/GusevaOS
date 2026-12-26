# Этап 557 — SAFE-05: CPL3/QEMU максимальная задержка таймера

**Статус:** PASS в целевом гостевом сценарии; SAFE-05 в целом остаётся открытым.

## Цель

Проверить через CPL3 syscall 69, что запрос таймера с задержкой `u64::MAX` не превращается в немедленно готовое событие при насыщении дедлайна.

## Результат

- Компонент создаёт таймер с максимальной задержкой; `deadline_after` насыщает срок до `u64::MAX`.
- Короткий `wait-any` с отдельным timeout=2 возвращает `IPC_TIMEOUT`, а не индекс готового timer source.
- syscall 70 отменяет исходный timer; повторная отмена возвращает `IPC_STALE`.
- Гостевой маркер `SAFE05_TSAT_PASS` найден и обязателен в `test_boot.py` и `qemu_acceptance.py`.
- Образ QEMU: SHA-256 `206dab3dcab13ca471f7e0bf4ae841fa0721abdc49fc60f643dace874adaefb1`. Профиль: QEMU 11.1.0, q35/TCG, 128 МиБ, 1 CPU; 2 компонента, освобождено 42 страницы, faults=0, остаточные capabilities/requests/device leases/object references=0.
- Сборка, `tests/kernel/test_boot.py` и `tools/host/qemu_acceptance.py` завершились PASS. `py_compile` и `git diff --check` прошли.

## Изменения

- `src/drivers/platform_device.gsl`: гостевой сценарий максимального дедлайна и проверка timeout/cancel/stale.
- `tests/kernel/test_boot.py`, `tools/host/qemu_acceptance.py`: обязательный маркер `SAFE05_TSAT_PASS`.
- Уточнены чек-лист, roadmap, changelog, описание таймерного контракта и реестр архитектурных решений. Исправлена ссылка в roadmap: описание этапа 556 теперь ведёт на отчёт 556.

## Границы

Это подтверждает только однопроцессорный сценарий CPL3/QEMU. Проверка не закрывает SAFE-05, cancel/fire race, SMP, полную K8-регрессию или реальное оборудование. При `ticks == u64::MAX` счётчик насыщен; контракт монотонного времени уже описывает, что дальнейшие сроки истекают немедленно.

Backup перед работой: `a737fe5bc75f9207dd8491ff8e279498dd1af7c8` (`backup/stage-snapshots`). SHA-256 `platform_device.gsl`: `9bc57f81cd10f098b7eb1b44cf7dd2b3ddcc0343558f6bdb87dc67287f821da0`.
