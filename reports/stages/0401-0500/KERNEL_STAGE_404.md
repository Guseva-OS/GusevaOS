# Этап 404 — SAFE-04: привязка ответа syscall 8 к запросу

**Статус:** целевой CPL3/QEMU-профиль PASS; карточка передана на проверку. SAFE-04 остаётся открытым.

## Результат

Служба CPL3 в профиле `ipc-payload` отправила через syscall 8 ответ с чужим ID запроса, затем ответ с изменённым сроком. Оба вызова вернули `IPC_BAD_MESSAGE`. После восстановления исходных полей тот же билет успешно завершил запрос. Это подтверждает, что ошибки корреляции не погасили ожидающий IPC-запрос.

## Приёмка

- Сборка: `python -X utf8 tools/host/build.py --out TEMP/stage404-reply-correlation --platform-case ipc-payload` — PASS.
- QEMU: `python -X utf8 tests/kernel/test_boot.py --build TEMP/stage404-reply-correlation --timeout 180` — PASS.
- QEMU 11.1, q35, TCG, 128 МиБ RAM, 1 CPU; 2 CPL3-компонента завершены; возвращено 29 страниц; faults и остаточные запросы, полномочия, device leases и object references — 0.
- Маркер гостя: `SAFE-04-404: syscall 8 отклонил чужой ID и изменённый срок; исправленный ответ принят по тому же билету`.
- SHA-256 образа: `a9537758fe0389b932e8cd3d03ce13190c7adf8e6389a6acc380373d9e7ddfec`; EFI SHA-256: `0e64c8a526a0b639b8a24cf0aecbfb933f94a3bf5b645bafd748fb3becab33d7`.
- Предэтапный Office Git snapshot: `4a9594dc2c68e0e0f3b24893a526cad587fe64c8`.

## Изменённые файлы

Сравнение с предэтапным snapshot 404:

- `src/apps/ipc_полезная_нагрузка_служба.gsl` — +5/−0 строк; две проверки корреляции ответа и восстановление исходного заголовка.
- `src/kernel/core/platform_acceptance.gsl` — +1/−0; диагностический маркер успешного сценария.
- `tests/kernel/test_boot.py` — +1/−0; требование нового маркера.
- `tools/host/platform_check.py` — +4/−1; метаданные проверок и комментарий профиля.
- Новый `docs/stages/KERNEL_STAGE_404.md` — 26 строк; этот отчёт.
- Новый `docs/reports/control-center/SAFE-04-SYSCALL8-REPLY-CORRELATION-404.md` — отдельное резюме результата.
- `docs/roadmap/KERNEL_ROADMAP.md`, `docs/roadmap/KERNEL_CHECKLIST.md`, `CHANGELOG.md` — актуальная точка и история этапа.

Артефакты: `TEMP/stage404-reply-correlation/`.

## Границы

Проверен один адресный профиль syscall 8 на одном CPU. Полная SAFE-04/K8-регрессия, SMP и испытание на физическом оборудовании не выполнялись. Этап не закрывает SAFE-04.
