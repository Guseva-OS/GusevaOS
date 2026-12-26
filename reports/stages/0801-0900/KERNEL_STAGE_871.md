# Этап 871 — DEV-04: однократное восстановление QI после IQE

**Дата:** 30 ноября 2026 года  
**Результат:** PASS для целевого Intel q35/TCG QEMU сценария восстановления; DEV-04-660 остаётся в работе.  
**Область:** сериализованный однопроцессорный профиль E1000/VT-d.

## Резервная точка

До начала изменений создан и отправлен Office snapshot этапа 871: `354963d0610a5ac475f5fd427dad5ab32a813cb7`, ветка `office/backup/stage-snapshots`.

## Что изменено

- `src/kernel/core/platform_dma.gsl`: добавлен ограниченный recovery только для текущего синхронного owner-bound запроса. До очистки IQE проверяются активный runtime/QIES, точные IQH/IQT/IQA, владелец, IOVA, token и возможность восстановить конкретную пару Device-TLB + WAIT. Состояние остаётся защёлкнутым при отказе preflight или восстановления.
- После исправления и readback дескриптора очищается только IQE; ожидаемый IQT публикуется повторно, затем ядро ограниченно ждёт и проверяет completion и конечные регистры. Ресурсы освобождаются только после подтверждённого WAIT.
- `src/kernel/core/platform_runtime.gsl` передаёт в recovery kernel state отдельно от DMA registry; существующая проверка guest MMIO теперь ожидает заявленный CPL3 exit code `74702`.
- `src/kernel/core/platform_acceptance.gsl` и `tools/host/qemu_acceptance.py` проверяют recovery marker, чистый FSTS, успешный WAIT и освобождение owner, domain и pin.

## Приёмка и наблюдаемые данные

Артефакты находятся в `TEMP/stage871-qi-recovery`:

- Сборка EFI завершилась `build_status=success`; образ EFI — 1 690 112 байт, SHA-256 `2e15b4653bb3ec21d0c12197d37a7e277dd553610693b0507749ede03c591b09`.
- Дисковый образ — 17 825 792 байта, SHA-256 `48224cd480c735167cf7f7138e9239a2d912661cb0817d1ca2bf2fbf19f3332e`.
- `python -X utf8 tools/host/qemu_acceptance.py --build TEMP/stage871-qi-recovery --iommu-profile intel --timeout 120` — PASS; `platform-report.json` сообщает `PASS`.
- QEMU создал IQE (`FSTS=16`) при нулевом WAIT completion. Гость подтвердил согласованный owner-bound контекст, восстановил дескриптор, очистил IQE, повторно опубликовал IQT, дождался WAIT (`completion=1`, `FSTS=0`, `IQH=IQT=80`) и только затем освободил pin/domain и owner slot 32. Отчёт обозначает сценарий как `PASS_QEMU_IQE_RECOVERED`.
- Существующие PCI lease/MMIO и CPL3 TX acceptance в том же профиле также прошли; host acceptance проверяет ровно ожидаемый TX кадр.

## Границы результата

PASS относится только к воспроизводимому single-CPU QEMU TCG профилю с эмулируемым Intel VT-d и намеренной порчей owner-bound дескриптора. Это не подтверждает физический VT-d/NIC, SMP или полную K8-регрессию после изменения.

Отдельный отрицательный тест, где preflight намеренно получает неверные owner/IOVA/ring значения и доказывает отказ без очистки IQE, ещё не выполнен. Нельзя считать доказанными recovery для произвольных IQE или автоматическое исправление неизвестной порчи. Эти проверки остаются открытыми; DEV-04-660 не закрывается.

Приложенный пользователем UART-журнал этапа 870 отдельно подтверждает `MOUSE:READY/DONE`, доставку IRQ/ACK и возврат ID syscall 30, но не связан с этой QI-приёмкой и не доказывает запуск видимого окна.

## Файлы и строки

| Файл | Назначение | Строки |
|---|---|---:|
| `docs/stages/KERNEL_STAGE_871.md` | Отчёт этапа | 50 |
| `docs/reports/control-center/DEV-04-QI-IQE-RECOVERY-871.md` | История карточки и результат | 24 |
| `src/kernel/core/platform_dma.gsl` | Ограниченное восстановление QI | 4 360 всего |
| `src/kernel/core/platform_runtime.gsl` | Передача kernel state и acceptance | 6 162 всего |
| `src/kernel/core/platform_acceptance.gsl` | Гостевые условия этапа 871 | 2 738 всего |
| `tools/host/qemu_acceptance.py` | Проверки host acceptance и отчёт | 6 659 всего |
| `TEMP/stage871-qi-recovery/platform-report.json` | Машинный результат QEMU | 5 304 байта |
| `TEMP/stage871-qi-recovery/qemu-console.log` | UART/QEMU вывод | 47 121 байт |
| `CHANGELOG.md` | История изменений | обновлено |
| `docs/roadmap/KERNEL_CHECKLIST.md` | Чек-лист | обновлено |
| `docs/roadmap/KERNEL_ROADMAP.md` | Текущая точка | обновлено |
