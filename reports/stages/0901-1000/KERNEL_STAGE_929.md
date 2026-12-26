# Этап 929 — SAFE-09: действующий shared-page token чужого получателя

**Статус этапа: PASS — ограниченный UP/QEMU-профиль. SAFE-09 в целом остаётся открыт.**

## Критерий

Клиент выдаёт shared-page token службе и передаёт запрос. Служба успешно подключает страницу, затем передаёт драйверу именно клиентский token, пока он всё ещё привязан к службе. Syscall 78 драйвера должен завершиться `IPC_DENIED` (не `IPC_STALE`); отказ передаётся по IPC обратно службе и клиенту, запрос завершается `FAILED`, ATA I/O не выполняется, ресурсы очищаются.

## Реализация

- Добавлен изолированный профиль `--blk-forged-driver-token-test` для BLK-01 LBA 2/count 1.
- Клиент передаёт режим службе через IPC payload. Служба удерживает своё отображение активным до отказа драйвера, а затем штатно отсоединяет его.
- Guest acceptance проверяет `IPC_DENIED`, отказной reply и состояние `FAILED`.
- Host trace validator связывает grant клиента службе, успешный attach службы, отдельный grant службы драйверу, syscall 78 драйвера с чужим token, IPC-ответы и detach службы после отказа.

## Предэтапный snapshot

Office Git, `backup/stage-snapshots`: `35bf23321a7884c42e264105ad04658fa9e7e1ac`.

## Приёмка

Сборка:

```text
python tools/host/build.py --out TEMP/stage929-blk-cross-recipient-token --platform-case blk-route --blk-request-count 1 --blk-request-lba 2 --blk-expect-reject --blk-forged-driver-token-test
```

QEMU:

```text
python tools/host/qemu_acceptance.py --build TEMP/stage929-blk-cross-recipient-token --timeout 30
```

Результат `boot-report.json`: PASS; QEMU 11.1.0, q35/TCG, один CPU, 128 MiB; гостевая система завершилась штатным halt. Образ SHA-256: `8e6bb1fa8b736607d35fef46fc9068bc58b18077132876295642de403dc6605b`.

Подтверждённая последовательность из `boot.log`:

1. Клиент 65537 выдал token 1 службе 65538 (syscall 77).
2. Служба 65538 успешно подключила token 1 (syscall 78, адрес `34360819712`), затем выдала драйверу 65539 отдельный token 2.
3. Драйвер 65539 вызвал syscall 78 с token 1 и получил `18446744073709551599` (`IPC_DENIED`).
4. Драйвер отправил отказной IPC reply; служба ответила клиенту. Только после отказа служба выполнила syscall 80 для своего отображения.
5. Гостевой маркер `BLK_ROUTE_REJECT_PASS`; 3 компонента запущены, faults=0, 56 страниц возвращены; ядро остановлено штатно.

QEMU block statistics: 0 байт чтения, 0 операций/байт записи. SHA-256 тестового fixture до и после совпадает: `4a6104adfcb0a033a312775179b2e5d8a8d599a3c1acf4e1e6cabdfcc370594f`. Это подтверждает отсутствие ATA I/O в данном профиле.

**Оговорка о метаданных:** в сохранённом `boot-report.json` есть устаревшая поясняющая строка, будто token был отсоединён до отказа. Она неверна и не используется как доказательство. Исполняемый trace в `boot.log` однозначно показывает: отказ `IPC_DENIED` предшествует syscall 80 службы. Строка в исходном формирователе отчёта исправлена после запуска; QEMU повторно ради этого описательного изменения не запускался.

## Границы результата

Принят только этот один UP/QEMU-сценарий привязки действующего token к получателю. Не закрыты SAFE-09, полная K8-регрессия, физическое устройство/носитель, конкурентное изменение отображения, иные forged values, отказные буферы и сценарии timeout/cancel/owner-exit.

## Файлы этапа

- Изменены: `src/apps/blk01_клиент_маршрута.gsl`, `src/services/blk01_служба_блоков.gsl`, `src/kernel/core/platform_acceptance.gsl`, `tools/host/build_impl.py`, `tools/host/qemu_acceptance.py`, `tools/host/platform_check.py`.
- Созданы: `docs/stages/KERNEL_STAGE_929.md`, `docs/reports/control-center/SAFE-09-BLK-CROSS-RECIPIENT-TOKEN-929.md`.
- Обновлены: `CHANGELOG.md`, `docs/roadmap/KERNEL_ROADMAP.md`, `docs/roadmap/KERNEL_CHECKLIST.md`.
- В этом отчёте 36 строк; отчёт Control Center на момент оформления — 18 строк. Изменённые исходники: клиент — 93 строки, block-служба — 103, `platform_acceptance.gsl` — 2785, `build_impl.py` — 885, `qemu_acceptance.py` — 6937, `platform_check.py` — 5155. Полные текущие числа строк всех затронутых документов и артефактов приведены в отчёте Control Center.
