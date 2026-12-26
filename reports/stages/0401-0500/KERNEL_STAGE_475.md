# Этап 475 — SAFE-04: незарегистрированные syscall-слоты внутри ABI

**Решение Codex: принять адресный CPL3/QEMU-сценарий. SAFE-04 остаётся открытым.** Предэтапный снимок отправлен в Office Git: `2072c0d756b56bb793c2e71a0a32fd45d7fe7fd0` (`backup/stage-snapshots`).

## Результат

Проверены все 18 незанятых номеров внутри диапазона syscall 1–80: `1, 13–16, 20, 51–52, 57–61, 64–67, 71`. Два CPL3-компонента вызвали каждый номер с тремя враждебными аргументами `U64_MAX`. Все 36 вызовов вернули `IPC_BAD_MESSAGE`; ядро не трактовало аргументы как пользовательские адреса и продолжило работу.

Ранее принятые проверки незарегистрированных syscall 0, 50, 81, 999 и `U64_MAX` сохранены. Профиль завершился `KERNEL: halt`: три компонента очищены, возвращено 648 страниц, `faults=0`, остаточные ссылки реестра и device leases равны 0. QEMU: 11.1.0, q35/TCG, 128 МиБ, 1 CPU.

## Проверка

```powershell
python -X utf8 tools/host/build.py --out TEMP/stage475-safe04-unknown-holes --platform-case scheduler-latency
python -X utf8 tests/kernel/test_boot.py --build TEMP/stage475-safe04-unknown-holes --timeout 180
```

Сборка успешна. Финальный QEMU и host acceptance — **PASS**. `platform-report.json` содержит 18 проверяемых значений и 36 результатов `IPC_BAD_MESSAGE`; `boot-report.json` подтверждает остановку CPU после штатного `KERNEL: halt`.

В первых двух попытках исправлены дефекты самой приёмки: диагностический хук сначала не защищал чтение нулевого адреса данных, а `test_boot.py` не учитывал fault-injection события, хотя `qemu_acceptance.py` уже учитывал. После правок сборка обновлена, финальный QEMU прогон один раз прошёл полный host acceptance. Эти ошибки не являются дефектами обработчика незарегистрированных syscall.

Образ SHA-256: `3a8718caabdcef8ccc700d947d0dcdcfc4432bd45c6c142a7d93cca166ff68e9`. EFI SHA-256: `40380dea2abcf49fb578355488c86dc765e770f527e207677c8f0cd5430b93e3`.

## Изменения и границы

В тестовом CPL3-профиле добавлен sweep незарегистрированных слотов; диагностический вывод ограничен только этими 18 номерами и защищён проверкой ненулевого адреса данных. Host checker требует ровно два результата на каждый номер. `test_boot.py` синхронизирован с уже применяемым в `qemu_acceptance.py` учётом преднамеренных PMM fault injections профиля `scheduler-latency`.

Проверка подтверждает default-отказ текущего ABI в указанном однопроцессорном профиле. Она не доказывает SMP, полный K8 или устойчивость к конкурирующему изменению таблиц страниц. ABI не расширялся; SAFE-04 остаётся открытым.

## Файлы этапа

| Файл | Назначение | Строк сейчас |
| --- | --- | ---: |
| `src/drivers/platform_scheduler_latency.gsl` | CPL3-вызовы 18 незарегистрированных номеров | `836` |
| `src/kernel/core/platform_runtime.gsl` | Защищённый адресный диагностический вывод | `4323` |
| `tools/host/platform_check.py` | Проверка 36 гостевых результатов | `3465` |
| `tests/kernel/test_boot.py` | Учёт ожидаемых PMM fault injections | `755` |
| `docs/roadmap/KERNEL_ROADMAP.md` | Актуальная точка ядра | `328` |
| `docs/roadmap/KERNEL_CHECKLIST.md` | Чек-лист и индекс этапов | `738` |
| `CHANGELOG.md` | История этапа | `3077` |
| `docs/stages/KERNEL_STAGE_475.md` | Отчёт этапа | создано, `43` строк |
| `docs/reports/control-center/SAFE-04-UNKNOWN-SYSCALL-HOLES-475.md` | История этапа для Центра | создано, `11` строк |
| `TEMP/stage475-safe04-unknown-holes/` | Сборка и результаты QEMU | `104` файлов; платформенный и загрузочный отчёты — PASS |
