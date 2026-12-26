# Этап 851 — DEV-04: постоянный VT-d base в состоянии ядра

**Статус:** targeted native PASS и EFI build success; DEV-04 остаётся частичным.

## Результат

Устранена зависимость будущего DMA reaper от boot-local переменной VT-d controller base.

- `kernel.gsl` передаёт проверенный `vtd_base` в `platform_acceptance_run`.
- Платформенная инициализация сохраняет значение в постоянном слоте состояния ядра `state + 65536 + 65512`.
- Добавлены kernel-only действия чтения/записи этого слота. Адрес должен быть выровнен на 4 КиБ и находиться ниже 4 ГиБ; `0` обозначает отсутствие доступного VT-d.
- Проверка отказов подтверждает, что невыровненный и выходящий за пределы адрес не затирают ранее сохранённое значение.

## Проверки и границы

- `python -X utf8 -m unittest tests.kernel.test_platform.PlatformTests.test_common_objects_and_devices` — **PASS**, 1/1 за 19.437 с. Native GSL harness проверил aligned base, чтение сохранённого значения, отказ для `0x1001` и `0x100000000` без мутации, а также представление отсутствующего VT-d нулём. В том же прогоне PASS общий lifecycle для 1/3/7/32 компонентов, 1500 IPC-обменов и сценарии DEV-04 этапа 850.
- `python -X utf8 tools/host/build.py` — **success**. EFI PE32+ image; загруженный образ 4 960 256 байт; disk image 17 825 792 байта; SHA-256 disk image `7cd8c68cdd65d7395b4625340c6543b0d5718cd3b22e0e1610d018e7699a9050`.
- Сборка сообщает `boot_test: not run by build.py`; QEMU/гость и физический IOMMU не проверялись. База теперь хранится постоянно, но production QI coordinator, кольцо, completion, публикация и аппаратный teardown ещё не реализованы этим этапом. GUI не запускался: изменялась внутренняя инфраструктура ядра.

Предэтапный Office Git snapshot: `e53d3d9498a34eb5b910741c03daaa026be7b78a`.

## Файлы

| Файл | Назначение | Строки; изменение этапа |
|---|---|---:|
| `src/kernel/core/platform_dma.gsl` | постоянное kernel-only хранение и чтение VT-d base | 2895; +23 строки net |
| `src/kernel/core/platform_acceptance.gsl` | принять base из загрузчика и сохранить при старте platform state | 1966; 2 изменённые строки |
| `src/kernel/core/kernel.gsl` | передать обнаруженный base в платформенную инициализацию | 2558; 1 изменённая строка |
| `tests/kernel/test_platform.py` | валидный base, отказные границы, сохранность значения и VT-d absent | 2474; +10/−0 |
| `docs/stages/KERNEL_STAGE_851.md` | отчёт этапа | 36 |
| `docs/reports/control-center/DEV-04-DMA-QI-RUNTIME-STATE-851.md` | отчёт карточки Control Center | 7 |
| `CHANGELOG.md` | история этапа 851 | 5415; +5/−0 |
| `docs/roadmap/KERNEL_ROADMAP.md` | актуальная точка DEV-04 | 252; +0/−0 |
| `docs/roadmap/KERNEL_CHECKLIST.md` | этап 851; DEV-04 остаётся частичным | 1022; +1/−0 |
| `work/stage851-native-test.log` | вывод целевой native-проверки | 15 |
| `work/stage851-build.log` | build manifest и результат сборки; локальный рабочий журнал | 242 |
