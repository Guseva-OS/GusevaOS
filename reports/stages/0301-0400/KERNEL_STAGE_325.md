# Этап 325 — IPC-06: подтверждение однопроцессорной атомарности снимка

## Цель

Проверить, существует ли в контракте KERNEL 1.0 на одном CPU возможность переключить контекст между проверкой пользовательских PTE и копированием IPC payload.

## Результат

- Источник IDT задаёт syscall-вектор 128 атрибутом `0xEE`: present, DPL 3, тип 64-битного interrupt gate (`0xE`). В отличие от trap gate, interrupt gate аппаратно очищает IF при входе.
- `process_syscall_entry` сохраняет контекст и вызывает GSL-диспетчер без `STI`; прерывания остаются запрещены до `IRETQ`, который восстанавливает прежний RFLAGS.
- При поддерживаемом одном CPU таймерное вытеснение и исполнение другого компонента между проверкой диапазона и снятием payload-снимка невозможны. Отдельная блокировка или второй syscall-вектор не требуются.
- Добавлена адресная проверка генерации IDT-шлюза, чтобы будущая смена его типа не сняла эту гарантию незаметно.
- Предэтапный резерв отправлен: `backup/stage-snapshots`, commit `8d2a36ec37591258b8ad7ace5c5c92c59d5e6139`.

## Проверки

- `python -X utf8 -m unittest discover -s tests/compiler -p test_user_actions.py -k syscall_uses_user_accessible_interrupt_gate -v` — PASS.
- `python -X utf8 tools/host/build.py --out TEMP/stage325-ipc-interrupt-gate --platform-case ipc-sender-exit-payload` — PASS.
- `python -X utf8 tests/kernel/test_boot.py --build TEMP/stage325-ipc-interrupt-gate --timeout 35` — QEMU PASS: 11.1.0, q35/TCG, 128 МиБ, 1 CPU; завершение отправителя очищает payload, получатель отвечает `IPC_EMPTY`; 2 компонента завершены, возвращено 20 страниц, faults и остаточные запросы/capabilities/device leases/object references — 0.
- SHA-256 образа: `3841a607863108b2e69853061e9f421a12fe14f6a71ace4322ce98560173729c`.

## Границы

IPC-06 принят в зафиксированной конфигурации одного CPU. Это не доказывает безопасность при SMP: при нескольких CPU одного IF недостаточно, потребуется фиксация или версионирование отображений. Полная K8-регрессия не проводилась. Полный модуль `test_user_actions.py` имеет существующую ошибку в `test_user_program_and_bounded_fault_codegen` (компиляция `demo.gsl`, строка 21: `invoke requires a user machine action`); новый целевой тест шлюза отдельно прошёл.
