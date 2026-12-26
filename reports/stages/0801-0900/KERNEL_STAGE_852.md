# Этап 852 — DEV-04: подготовка kernel-owned VT-d QI буферов

**Статус:** завершён по native-targeted проверке и EFI-сборке; DEV-04 остаётся частичным.

## Результат

При старте платформы ядро читает `ECAP.QI` только для валидированного сохранённого VT-d base и, если функция доступна, резервирует через PMM две страницы ниже 4 ГиБ: QI descriptor ring и WAIT completion page. Обе страницы очищаются до публикации адресов в постоянном состоянии ядра. QIES не включается, descriptors не публикуются, DMA teardown остаётся закрытым.

Статусы runtime: `0` — отсутствует/не готово; `1` — обе страницы подготовлены; `2` — возврат частичной аллокации не подтверждён, страница остаётся закреплённой; `3` — повреждено или противоречиво сохранённое состояние. При нехватке второй страницы первая возвращается PMM; если возврат не подтверждён, её адрес сохраняется как pinned. Повторная инициализация валидного состояния не выделяет страницы повторно.

## Проверки и границы

- `python -X utf8 -m unittest tests.kernel.test_platform.PlatformTests.test_common_objects_and_devices` — **PASS**, 1/1 за 19.347 с. Native GSL harness проверил PMM allocation ниже 4 ГиБ, выравнивание и различие страниц, очистку обеих страниц до публикации, повторный вызов без новой аллокации, отсутствие мутации без `ECAP.QI`, отказ при отсутствии VT-d и rollback первой страницы при нехватке второй. В том же прогоне прошли общий платформенный цикл (1/3/7/32 компонента, 1500 обменов), DMA-QI preflight и synthetic reaper receipt.
- `python -X utf8 tools/host/build.py` — **success**, EFI PE32+, загруженный образ 4 960 256 байт, disk image 17 825 792 байта, SHA-256 `8d29863ef45c4abaaa031a1e76591210f52b1b8f2fd67563af38ad8900430cdc`.
- Сборка указывает `boot_test: not run by build.py`. QEMU/гость, реальные VT-d регистры, включение QIES, выдача команд QI, физическое DMA и полная K8-регрессия не проверялись. Графический стенд не запускался: этот этап меняет внутренности ядра.

Предэтапный Office Git snapshot: `97afcf85ce1ad02470bad58464b710488e97acef`.

## Файлы

| Файл | Назначение | Строки после этапа; изменение |
|---|---|---:|
| `src/kernel/core/platform_dma.gsl` | выделение, проверка и сохранение QI ring/completion страниц | 2949; +54 строки |
| `src/kernel/core/platform_acceptance.gsl` | проверка ECAP.QI и подготовка буферов при старте платформы | 1966; 1 длинный boot-path оператор изменён |
| `tests/kernel/test_platform.py` | native проверки буферов, PMM rollback и gating | 2515; +41 строка |
| `docs/stages/KERNEL_STAGE_852.md` | отчёт этапа | 38; новый |
| `docs/reports/control-center/DEV-04-DMA-QI-RUNTIME-BUFFERS-852.md` | карточка Control Center | 7; новый |
| `CHANGELOG.md` | история разработки | 5420; +5 строк |
| `docs/roadmap/KERNEL_ROADMAP.md` | актуальная точка DEV-04 | 252; одна строка обновлена |
| `docs/roadmap/KERNEL_CHECKLIST.md` | актуальная точка и отметка отчёта этапа | 1023; +1 строка |
| `work/stage852-native-test.log` | журнал целевого native-теста | 17; локальный рабочий журнал |
| `work/stage852-build.log` | build manifest | 242; локальный рабочий журнал |
| `work/stage852-progress.log` | запись прогресса в карточке до изменений | 17243; локальный рабочий журнал |
| `work/stage852-office-backup.log` | подтверждение предэтапного Office Git snapshot | 1342; локальный рабочий журнал |
| `work/stage852-control-center-stage.log` | событие завершённого этапа в Control Center | 17252; локальный рабочий журнал |
| `work/stage852-control-center-offline.log` | результат обновления автономной панели | 1; локальный рабочий журнал |
| `work/control-center/offline-data.js` | снимок реестра, чек-листа и отчётов для офлайн-панели | 1; сгенерирован |
| `work/control-center/registry.sqlite3` | локальная база событий и истории карточки | двоичный файл; обновлена |
