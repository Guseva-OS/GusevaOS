# Этап 1022 — FAIL-06: сгруппированная CPL0 x87/SSE acceptance

**Результат: PASS в UP/QEMU; FAIL-06 закрыт в согласованной границе KERNEL 1.0.** SCHED-05 уже принят на этапе 903; его не переоткрывали.

## Предэтапный резерв

- Office Git snapshot: `d9d984f89fe0bedcce2191a584c052f6637c3596` (`backup/stage-snapshots`).
- Рабочая папка: `<локальная папка>`.

## Сгруппированные гостевые проверки

| Сценарий | QEMU | Результат |
|---|---|---|
| CPL0 x87 `#MF`, vector 16 | QEMU 11.1.0, q35, TCG, `qemu64`, UP | PASS; ошибка `0`; GUSPAN2 `VALID002`; CPU state `HLT=1` |
| CPL0 SIMD `#XM`, vector 19 | QEMU 11.1.0, q35, WHPX, `max`, UP | PASS; ошибка `0`; GUSPAN2 `VALID002`; остановка подтверждена `CLI → HLT → JMP panic_halt` |

Обе сборки используют build fingerprint `248fed8d3137350e833de8f4f226ca48b3499efa5f71788344dd8a1a7b29ed76`. `test_boot.py` независимо проверил ожидаемый вектор, error code, panic record, fingerprint и fail-stop путь.

### Наблюдаемое различие TCG/WHPX

Профиль `#XM` под TCG (модели `qemu64` и `max`) дошёл до штатного `KERNEL: halt`, не сформировав vector 19. QMP показал выполненный `DIVSS` (`XMM0=+Inf`, `MXCSR=0x4`) при `CR4=0x668`; это не засчитано как PASS. Тот же образ под WHPX сформировал vector 19 и прошёл проверку записи и остановки. Поэтому приёмка `#XM` опирается на WHPX; воспроизводимость `#XM` именно под TCG остаётся ограничением эмулятора/профиля, а не утверждением о PASS.

## Изменения

- Добавлены тестовые триггеры CPL0 `#MF` и `#XM` в `src/kernel/arch/x86_64/exception_codegen.py`; тестовый `#XM` — не замаскированное деление SSE на ноль.
- `tests/kernel/test_boot.py` теперь принимает выбор QEMU accelerator/CPU, добавляет QMP register dump при timeout и распознаёт panic HLT loop при WHPX, где QEMU не выставляет TCG-флаг `HLT=1`.
- Исправлено описание результата в panic report для векторов 16 и 19.
- `python -m py_compile src/kernel/arch/x86_64/exception_codegen.py tools/host/build_impl.py tests/kernel/test_boot.py` — PASS.

## Файлы и объём изменений

| Файл/артефакт | Назначение | Строк / изменение относительно Office snapshot |
|---|---|---:|
| `src/kernel/arch/x86_64/exception_codegen.py` | Генерация тестовых CPL0 `#MF/#XM` | 457; +20/−1 |
| `tests/kernel/test_boot.py` | QEMU profile, panic record и stop-evidence acceptance | 1113; +68/−8 |
| `tools/host/build_impl.py` | Селекторы тестовых panic-сборок | 1268; +11/−3 |
| `docs/roadmap/KERNEL_CHECKLIST.md` | Статус FAIL-06 и точная граница | 1126; +1/−1 |
| `docs/roadmap/KERNEL_ROADMAP.md` | Текущая проверенная точка | 320; +3/−1 |
| `CHANGELOG.md` | Запись результата этапа | 4596; +7/−0 |
| `docs/stages/KERNEL_STAGE_1022.md` | Этот отчёт | 38 строк |
| `docs/reports/control-center/FAIL-06-CPL0-FP-1022.md` | Отчёт карточки | 24 строки |
| `TEMP/stage1022-final-mf/`, `TEMP/stage1022-final-xm/` | Сборки, гостевые логи и диагностические JSON | по 36 файлов; суммарно 45,072,073 и 45,072,399 байт |
| `work/control-center/offline-data.js` | Обновлённый автономный снимок панели и реестра | 1 строка; 14,343,283 байт |

Главные бинарные результаты в каждой сборке: `BOOTX64.EFI` — 2,047,488 байт; `guseva-p0.img` — 17,825,792 байт. Промежуточные объектные файлы учтены в размерах каталогов артефактов.

## Артефакты

- `TEMP/stage1022-final-mf/`: сборка и отчёт `#MF`; EFI SHA-256 `637b756aecc9de8503abc41e7dbad161053530e7139c8667a88f87dd5523f331`, образ `a581853ce5e33cc45608fe1319b1d770f32cca32bf67afa0fa80e2060c6e8797`.
- `TEMP/stage1022-final-xm/`: сборка и отчёт `#XM`; EFI SHA-256 `6d18310e2f572a7c5369e02a3f24968944705aaca87f5ea7ae547a077dbc82b3`, образ `1a4b3a01f9af62e1699f16251bbb96ccf9d39c0c708638068415026ed25c386c`.
- K8 host suites: последняя подтверждённая полная кампания — этап 907 (40 compiler, 26 integration, 166 kernel PASS). Этап 1022 меняет только тестовые генераторы/приёмщик; полный K8 не повторялся.

## Границы

Этап закрывает оставшиеся указанные для FAIL-06 CPL0 `#MF/#XM` и исправляет устаревшую ссылку на повторную приёмку SCHED-05. Он не означает SMP, физическую аппаратную приёмку, AVX/XSAVE, новый полный K8-прогон или поддержку `#XM` профилем TCG.
