# Этап 563 — SAFE-05: syscall 72 отклоняет адрес вне data-диапазона

**Результат:** PASS для отказа на границе data-диапазона, CPL3/QEMU, один CPU. Поздний аудит выявил, что он не подтверждал PTE `RO/X`; исправлено этапом 566.

## Задача

Проверить отказ syscall 72 для адреса вне разрешённого syscall диапазона. В первоначальном описании сценарий ошибочно трактовался как проверка `RO/X`; последующий аудит показал, что предварительная data-range проверка останавливала вызов до PTE resolver.

## Результат и доказательства

- CPL3 прочитал первое выровненное слово своего кода по адресу `34359738368`.
- syscall 72 получил это слово как expected и отличающееся на один бит replacement. Возвращён `IPC_BAD_POINTER`; повторное чтение показало неизменённое слово. Отказ произошёл в `platform_user_range`; PTE resolver не вызывался, поэтому этот этап не доказывает RW/NX-отказ.
- Маркер `SAFE05_CAS_RO_GUEST_PASS` добавлен в обязательные условия `tests/kernel/test_boot.py` и `tools/host/qemu_acceptance.py`; оба приёмщика прошли.
- Сборка и проверки: `python -X utf8 tools/host/build.py --out TEMP/safe05-cas-ro-563 --platform-case ожидание-многих`, `python -X utf8 tests/kernel/test_boot.py --build TEMP/safe05-cas-ro-563 --timeout 60` и `python -X utf8 tools/host/qemu_acceptance.py --build TEMP/safe05-cas-ro-563 --timeout 60` — PASS.
- QEMU 11.1.0, q35/TCG, 128 МиБ, 1 CPU; два компонента завершились, освобождено 43 страницы, contained faults и остаточные capabilities/requests/device leases/object references — 0.
- SHA-256 образа: `bb844b8067ca6364909bce9c4131f3f3f4b67fd6140effa8df6e254b7315e49e`. SHA-256 исходника драйвера, записанный сборщиком и сверенный локально: `55272109e1072484d988d53580f5c8e12fd431e5aff9b034d255aca2d4281ffd`.

## Уточнение архитектурного смысла после аудита

1. **Проблема:** syscall 72 пишет через ядро, поэтому одна лишь CPL3-доступность страницы не означает разрешение записи. Иначе kernel physical mapping может изменить исполняемый код в обход `RO`.
2. **Фактически проверено:** указатель вне data-диапазона получает `IPC_BAD_POINTER` без изменения слова. Данный сценарий остановлен range preflight и не проверял PTE/reverse map. Фактический отказ на `RO/X` PTE подтверждён только этапом 566 после расширения range preflight до private user VA диапазона компонента.
3. **Связи:** syscall 72, PTE flags, reverse map/владение кадром, CPL3 loader и синхронный UP syscall entry.
4. **Если ослабить проверку:** приложение сможет менять код, отображённый только для чтения и исполнения. Этот результат не доказывает SMP-атомарность или безопасность при конкурентной смене PTE.

## Изменённые файлы

- `src/drivers/platform_device.gsl` — добавлен guest сценарий для адреса code page; на исходной версии он проверил отказ вне data-диапазона, а не RO/X PTE; 14 строк.
- `tests/kernel/test_boot.py`, `tools/host/qemu_acceptance.py` — добавлено требование маркера; по 1 строке.
- `docs/roadmap/KERNEL_CHECKLIST.md` — текущая точка, счётчик и запись этапа; 3 добавления, 2 удаления.
- `docs/roadmap/KERNEL_ROADMAP.md`, `docs/architecture/РЕЕСТР_АРХИТЕКТУРНЫХ_РЕШЕНИЙ.md` — обновлена точка/свидетельство этапа.
- Созданы этот этапный отчёт (40 строк) и `docs/reports/control-center/SAFE-05-SYSCALL72-RO-CAS-GUEST-563.md` (13 строк).
- `CHANGELOG.md` — запись результата, 6 строк.

## Артефакты и изменения

- `TEMP/safe05-cas-ro-563/build-report.json` — 202 строки, 25 874 байта; `platform-report.json` — 119 строк, 3 338 байт.
- `TEMP/safe05-cas-ro-563/BOOTX64.EFI` — 1 325 056 байт; `guseva-p0.img` — 17 825 792 байта.
- Логи: `TEMP/safe05-cas-ro-563-build.log` — 202 строки; `TEMP/safe05-cas-ro-563-test-boot.log` — 561 строка; `TEMP/safe05-cas-ro-563-qemu-acceptance.log` — 562 строки. В гостевом журнале обоих приёмщиков присутствует `SAFE05_CAS_RO_GUEST_PASS`.
- Предэтапная резервная точка Office Git: `04572f714ebf59401633965a942956eb3a7020a5` (`backup/stage-snapshots`). Предыдущий ошибочно подписанный снимок `fa774b42…` не используется как backup этого этапа.

