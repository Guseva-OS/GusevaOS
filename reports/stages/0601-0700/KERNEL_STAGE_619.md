# Этап 619 — FAIL-05: отказ владельца volatile checkpoint

**Дата:** 23 ноября 2026 года  
**Карточка Control Center:** `FAIL-05-CHECKPOINT-OWNER-FAULT-619`  
**Предэтапный Office Git backup:** `23dabeb4dbf4719337d344036c9e3d8b4749d321`  
**Результат:** PASS для одного UP/QEMU-сценария потери CPL3-владельца checkpoint до передачи записи новой генерации службы.

## Цель и результат

После отказа первой генерации службы клиент-владелец записывает тестовый volatile checkpoint в собственную память, затем намеренно получает CPL3 page fault до отправки restore-запроса. Новая генерация службы остаётся в начальном состоянии: checkpoint не перенесён, прикладное состояние равно нулю. Служба штатно завершает этот тестовый сценарий. Отказ клиента изолирован; все 40/40 частных страниц процессов возвращены, активных полномочий, IPC-запросов и ожидающих процессов не осталось.

Это отказной тестовый профиль клиента и службы, а не checkpoint-механизм ядра. Ядро, syscall и внешний ABI на этапе не менялись. В GSL использованы русские имена новых переменных. Проверка подтверждает только поведение до передачи volatile-состояния; она не доказывает восстановление после сбоя супервизора, универсальный checkpoint ABI, устойчивость к потере уже принятого состояния или долговременное хранение. FAIL-05 остаётся открытым и частично реализованным.

## Проверка

- Предэтапный резерв успешно отправлен до изменений: `23dabeb4dbf4719337d344036c9e3d8b4749d321` (`office/backup/stage-snapshots`).
- Сборка: `python tools/host/build.py --out TEMP/stage619-checkpoint-owner-fault --supervisor-case state-owner-fault` — PASS.
- QEMU: `python tools/host/qemu_acceptance.py --build TEMP/stage619-checkpoint-owner-fault --timeout 35` — PASS.
- Среда: QEMU 11.1.0, q35/TCG, UEFI, 128 МиБ, один vCPU; `KERNEL: halt`.
- Проверяющий отчёт: `supervisor-report.json`, случай `state-owner-fault`; 2 запуска службы, 1 перезапуск, 2 IPC-соединения, 40 освобождённых страниц, 0 живых capability/requests/waiters. События супервизора: fault поколения 1, штатный выход поколения 2. CPL3-клиент изолирован с vector 14, error 20, fault address 1, RIP 1.
- EFI SHA-256: `dd1e843c62724c330989631d5b895fc23612dab12f65cbe437c74780d9f8259b`; образ SHA-256: `b7a98b6732ba6c75157b67776fa332fa8452915828090b9ff7a4422efbdd38bb`.

## Изменённые файлы

| Файл | Назначение | Изменение относительно предэтапного снимка |
|---|---|---:|
| `src/services/state_recovery_client.gsl` | Отказ владельца до restore IPC | +5 / −1 строка |
| `src/services/managed_service.gsl` | Состояние и контролируемое завершение новой генерации в тестовом профиле | +10 / −0 строк |
| `tools/host/app_build.py` | Сборка профиля `state-owner-fault` | +2 / −2 строки |
| `tools/host/supervisor_check.py` | Проверка фактического CPL3 fault, отсутствия restore и очистки | +12 / −4 строки |
| `docs/roadmap/KERNEL_CHECKLIST.md` | Уточнение частичного результата FAIL-05 | +3 / −1 строка |
| `docs/roadmap/KERNEL_ROADMAP.md` | Актуализация границы FAIL-05 | +1 / −1 строка |
| `CHANGELOG.md` | Журнал этапа | +6 / −0 строк |
| `docs/stages/KERNEL_STAGE_619.md` | Этот отчёт этапа | новый файл, 37 строк |
| `docs/reports/control-center/FAIL-05-CHECKPOINT-OWNER-FAULT-619.md` | Краткий отчёт для карточки Control Center | новый файл, 32 строки |

Результаты сборки и QEMU сохранены в `TEMP/stage619-checkpoint-owner-fault/`; это локальные артефакты, не исходники. Прогон — адресная UP/QEMU-проверка, не общая K8-регрессия, SMP или аппаратная приёмка.
