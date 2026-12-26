# Этап 553 — SAFE-05: границы syscall 69/70 для таймеров

**Статус:** целевой Windows native профиль PASS; SAFE-05 остаётся открытым.

## Какую проблему проверяли

Публичные syscall 69/70 создают и отменяют таймеры. Старый или чужой handle не должен отменить актуальный таймер; ошибочный вызов не должен менять запись или списание ресурса. Переполнение `ticks + delay` не должно перемещать срок назад.

## Механизм и связи

Срок вычисляется насыщающе до `u64::MAX`; handle включает поколение и слот, а отмена дополнительно сверяет владельца. Это связывает `deadline_after`, монотонные PIT ticks, timer record, resource charge и ожидания планировщика. Архитектурная причина записана в `ARCH-TIMER-DEADLINE-01`.

## Результат

- Нулевая задержка через syscall 69 дала `IPC_BAD_MESSAGE`; timer record и charge не изменились.
- При `ticks=UINT64_MAX−2` и задержке 5 срок стал `UINT64_MAX`; второй активный таймер получил `IPC_FULL` без изменения записи.
- Другой компонент не смог отменить handle (`IPC_STALE`); четыре неверных handle (нулевой, неверный слот, чужой слот, старое поколение) также дали `IPC_STALE` без изменения timer record и charge.
- Владелец отменил актуальный handle; повторная отмена вернула `IPC_STALE` без повторной очистки. Новый timer handle получил следующее поколение; старый handle остался stale; после отмены charge равен нулю.

## Проверка и границы

- `python -m py_compile tests/kernel/test_platform.py` — PASS.
- `$env:GUSEVA_PLATFORM_TIMER_SYSCALL_ONLY='1'; python -X utf8 -m unittest tests.kernel.test_platform.PlatformTests.test_common_objects_and_devices -v` — PASS, Windows native / Clang / rust-lld.
- `python -X utf8 -m unittest tests.kernel.test_platform.PlatformTests.test_common_objects_and_devices -v` — PASS, штатный профиль 1/3/7/32 компонентов и 1500 IPC exchanges.
- QEMU не запускался: здесь проверены нативные ветви dispatcher; этап 310 уже содержит гостевую приёмку границ таймера. Гонки отмены/срабатывания, SMP и полная K8-регрессия не проверялись.

Предэтапный Office Git backup: `2ca20a904a035bc1057fefa7cb0e4a06739aa179` (`553 — SAFE-05 syscall 69/70 timer handle fuzz`).

## Файлы этапа

Состав, назначение и число строк перечислены в отчёте Control Center (материал в рабочем архиве).
