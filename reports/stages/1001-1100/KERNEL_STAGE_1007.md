# Этап 1007 — SAFE-09 / FS-01: перезапуск после ATA WRITE EIO и fail-closed повторное открытие

**Статус:** PASS в ограниченном UP/QEMU профиле. SAFE-09 остаётся открыт.

## Цель и сценарий

Проверить интегрированный путь отказа записи: CPL3-клиент выполняет публичную запись, QEMU инъецирует ATA WRITE EIO, старый FS-01 переводит том в fail-closed, supervisor останавливает поколение службы и запускает замену. Замена принимает READ-handle IPC-запрос и отвечает без передачи байтов файла, отказывает в записи, закрывает handle; старое поколение handle и новый OPEN после отказа отклоняются как `IPC_STALE`.

## Реализация и исправления приёмки

- Клиент сохраняет параметры профиля в диагностическом буфере, который действительно читается platform acceptance.
- Приёмка повторного OPEN опирается на валидированный CPL3-клиентом ответ `IPC_STALE`; она не читает изменяемое частное состояние завершившегося FS-01 после того, как его память использовало новое поколение.
- Host verifier проверяет клиентские ответы, fail-closed состояние и устойчивые счётчики очистки. Убранные проверки касались только перезаписанных полей диагностики старого сервиса.
- Порядок гостевых маркеров и ожидаемые QMP-счётчики согласованы с фактическим маршрутом: 13 секторных чтений / 6656 Б в полном сценарии.

## Приёмка

- Предэтапный Office Git snapshot: `42d153f66fd4b74ef3a55c53b78a6ee155d62685`.
- Профиль собран в `TEMP/stage1007-fs-failure-restart-final/`.
- QEMU 11.1.0, q35/TCG, UEFI, 128 MiB, один CPU; `boot-report.json`: `result=PASS`, `cpu_halted=true`.
- Образ SHA-256: `9df90b453130ccfcccc5ffad1c161de58737a5c02ee677a4ad2ee9fbb08cffd2`.
- Гость подтвердил `FS01_PUBLIC_WRITE_DEVICE_FAILURE_LIFECYCLE_PASS`, `FS01_PUBLIC_WRITE_FAILURE_RESTART_PASS` и `FS01_PUBLIC_WRITE_DEVICE_FAILURE_REOPEN_PASS`.
- CPL3-проверка: старый handle и новый OPEN возвращают `IPC_STALE`; том/объект остаются неактивными; replacement принимает READ-handle запрос с ответом `value=0` (без file payload), отказывает WRITE и завершает CLOSE; повторного BLK I/O после stale/reopen нет.
- QMP: 13 чтений секторов / 6656 Б; 1 инъецированная неуспешная запись, 0 успешных записей, 0 FLUSH. Fixture SHA-256 до/после совпадает: `7e5aa509865198a5b41412ef790bf732027452c07f5c413a357f56be42dedccc`.

## Границы результата

Это один UP/QEMU сценарий на ATA fixture. READ после restart подтверждает IPC-обработчик и авторизацию handle, но не чтение или сравнение содержимого файла. Этап не подтверждает физический накопитель, power-loss, конкурентные записи, универсальную path containment/TOCTOU, все виды отказа восстановления или полную K8-регрессию. Этап 1007 принят в указанном объёме; SAFE-09 и KERNEL 1.0 не закрываются этим результатом.

## Артефакты и файлы

- `TEMP/stage1007-fs-failure-restart-final/boot-report.json`
- `TEMP/stage1007-fs-failure-restart-final/qemu-final.log`
- `TEMP/stage1007-fs-failure-restart-final/build-report.json`
- Изменённые исходники/приёмка: `src/apps/fs01_клиент_запроса.gsl`, `src/kernel/core/platform_acceptance.gsl`, `src/services/fs01_файловая_служба.gsl`, `tools/host/platform_check.py`, `tools/host/qemu_acceptance.py`.

## Созданные файлы и объём
| Файл | Строк |
|---|---:|
| `docs/stages/KERNEL_STAGE_1007.md` | 43 |
| `docs/reports/control-center/SAFE-09-FS01-FAILURE-RESTART-1007.md` | 27 |
| `TEMP/stage1007-fs-failure-restart-final/boot-report.json` | 2019 |
| `TEMP/stage1007-fs-failure-restart-final/qemu-final.log` | 2019 |
