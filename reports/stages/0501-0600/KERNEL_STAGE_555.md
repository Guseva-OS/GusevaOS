# Этап 555 — SAFE-05: отказ второго активного таймера в CPL3/QEMU

**Статус:** целевой CPL3/QEMU сценарий PASS; SAFE-05 остаётся открытым.

## Проверяемый риск

Компонент уже владеет активным таймером. Повторный syscall 69 не должен молча заменить его handle, потерять исходный timer record или выделить второй timer slot за пределом модели квот.

## Изменение и связи

В существующий гостевой сценарий добавлен второй syscall 69 до отмены исходного таймера. Ожидаемый результат — `IPC_FULL`. После основного IRQ/IPC сценария исходный handle передаётся в syscall 70 и должен отмениться с результатом 0. Маркер `SAFE05_TLIMIT_PASS` печатается только при обоих исходах; оба host-приёмщика требуют маркер.

Это закрепляет политику «один активный таймер на компонент»: создание, владение handle, слот и его ресурсный учёт остаются согласованы. В реестр архитектурных решений добавлено объяснение последствий замены этой политики.

## Результат

- GSL-сборка профиля `ожидание-многих` прошла.
- `test_boot.py` и `qemu_acceptance.py` прошли на QEMU 11.1.0, q35/TCG, 128 МиБ, 1 CPU.
- Гостевой журнал содержит `SAFE05_TLIMIT_PASS`; отчёт фиксирует 2 компонента, 41 освобождённую страницу, 0 faults и нулевые остаточные capabilities, IPC requests, device leases и object references.
- SHA-256 образа: `6407991b1b4a0028ecc9142cb09d3dd2ec220a9a31c0d94229406575ca30e8f1`.
- SHA-256 `src/drivers/platform_device.gsl`: `5cf2c12d66c0e7283594a83edb0405aa60fc959630056c146d87e4f2acff32ab`.

## Проверка и границы

- `python -X utf8 tools/host/build.py --out TEMP/safe05-timer-quota-555 --platform-case ожидание-многих` — PASS.
- `python -X utf8 tests/kernel/test_boot.py --build TEMP/safe05-timer-quota-555 --timeout 50` — PASS; проверяет `SAFE05_TLIMIT_PASS`.
- `python -X utf8 tools/host/qemu_acceptance.py --build TEMP/safe05-timer-quota-555 --timeout 50` — PASS; также требует `SAFE05_TLIMIT_PASS`.
- Первый вариант с отдельным ожиданием таймера сдвинул расписание готовых IPC-событий и привёл к timeout. В окончательной версии лишнее блокирующее ожидание убрано; итоговый профиль повторно собран и оба QEMU-приёмщика прошли.
- Гостевой этап не измеряет timer resource charge напрямую; точный native charge-путь проверен этапом 553. SMP, cancel/fire race и полная K8-регрессия остаются открытыми.

Предэтапный Office Git backup: `bde135550389e2dd443b14af850217f1b8c2e4da` (`555 — SAFE-05 guest timer quota denial preserves live timer`). Артефакты: `TEMP/safe05-timer-quota-555/{build-report,boot-report,platform-report}.json`.

## Файлы этапа

Состав файлов и построчные изменения перечислены в отчёте Control Center (материал в рабочем архиве).
