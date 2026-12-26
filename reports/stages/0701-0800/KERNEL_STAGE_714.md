# Этап 714 — UI-09: отдельное сетевое полномочие CPL3

**Статус:** завершён в заявленном объёме. UI-09 и сетевой пользовательский API остаются в работе.

## Результат

В реестр объявляемых полномочий добавлено отдельное `network_udp` (бит 2048). При запуске компонента это право может прийти только из доверенной загрузочной политики. Проверка полномочий учитывает его по полной идентичности и активному поколению. Без объявления `network_udp` запрос права отклоняется; имя приложения, его слот и наличие сетевого endpoint сами по себе право не дают. Неизвестные биты от 4096 и выше отвергаются.

Расширены границы допустимой маски в загрузочном манифесте, реестре компонентов и lifecycle allocator. Это только основа авторизации: syscall для регистрации/отправки/получения UDP ещё не добавлен, разрешение не предоставляет raw NIC, MMIO, порты, DMA или IRQ.

## Проверка

- `python -m unittest tests.kernel.test_components tests.kernel.test_lifecycle -v` — **9/9 PASS**. Проверены кодирование отдельного бита, отсутствие неявного права, проверка права живого экземпляра, отклонение следующего неизвестного бита, поколения и очистка lifecycle.
- `python tools/host/build.py --out TEMP/stage714-network-capability` — **EFI build PASS**, 9 компонентов; EFI **2 028 032 байта**, SHA-256 `666330201553b8d53cba5d7a8d37f4479c5986f1a0fb0f8c6c44ad5634e5b04a`; disk image SHA-256 `0e9a82069c7e8181bc4020df3d24f643d5487e160e8a6a0e5b92bfcb0e7e6fff`.
- Дополнительно запущен весь `tests/kernel`: **120 тестов, 14 ошибок**. Среди них есть существующие в незатрагиваемых этапом областях DEV-04 DMA root-entry assertion и компиляция `platform_core.gsl` с ошибкой `invoke requires a user machine action`. Полный kernel suite поэтому не принимается как зелёный; это сетевое изменение не исправляет и не скрывает эти ошибки.
- QEMU/guest и физическое сетевое устройство не проверялись.

## Границы результата

Подтверждены кодирование и kernel enforcement нового manifest bit, сохранение старого поведения остальных полномочий и обычная сборка EFI. Не подтверждены собственно CPL3 UDP syscalls/IPC, NIC RX/TX, аппаратный доступ, DMA/IRQ, QEMU и LAN. Следующий шаг — добавить узкий owner-bound syscall API и покрыть отказ по отсутствующему праву, stale generation, неверному буферу и чужому endpoint.

## Изменённые файлы

- `src/kernel/core/components.gsl` — 95 строк.
- `src/kernel/core/lifecycle.gsl` — 147 строк.
- `tools/host/component_policy.py` — 39 строк.
- `tests/kernel/test_components.py` — 154 строк.
- `docs/stages/KERNEL_STAGE_714.md` — 36 строк.
- `docs/reports/control-center/UI-09-NETWORK-CAPABILITY-714.md` — 25 строк.
- `docs/roadmap/KERNEL_CHECKLIST.md` — 909 строк.
- `docs/roadmap/KERNEL_ROADMAP.md` — 148 строк.
- `CHANGELOG.md` — 4543 строк.
- `work/control-center/UI-09-NETWORK-task.json` — 10 строк.
- `TEMP/stage714-network-capability/build-report.json` — 237 строк.

Предэтапный Office Git snapshot: `7fe0d859df8ebe7eaebbbed4adfc89db20b26c8b`.
