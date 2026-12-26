# Этап 850 — DEV-04: QI receipt для DMA владельца после завершения

**Статус:** целевой native lifecycle PASS; DEV-04 остаётся частичным.

## Результат

`dma_qi_завершение_проверить` теперь распознаёт `status 5` — завершённый владелец с ожидающим teardown — как отдельное допустимое состояние.

- Только совпавшие head/tail и WAIT completion без IQE/ICE/ITE переводят `status 5 → 4`.
- Неполный, просроченный или несовпадающий WAIT возвращает отказ, сохраняет `status 5` и счётчики; `p_reap` продолжает удерживать владельца.
- После проверенного receipt повторный `p_reap` завершает supervisor cleanup и освобождает synthetic owner/domain fixture.
- Поведение `status 2` и fault-quarantine `status 3` сохранено: активный домен не становится teardown-eligible по обычному WAIT; статус 3 проходит прежнюю проверку квитанции.

## Проверка и границы

`python -X utf8 -m unittest tests.kernel.test_platform.PlatformTests.test_common_objects_and_devices` — **PASS**, 1/1 за 19.422 с. Targeted native GSL lifecycle проверяет 1/3/7/32 компонента, 1500 IPC-обменов, штатную очистку reservation, удержание завершённого owner без receipt, отказ просроченной/несовпадающей квитанции без изменения status/counters и последующее освобождение после согласованного WAIT.

Сценарий status 2/5 синтетический; значения head/tail/completion передаются напрямую тестовому verifier. Этап не выполнял фактический MMIO, публикацию IQT, аппаратный QI, VT-d domain teardown, DMA page-table/PMM frame release, QEMU или K8. Поэтому он подтверждает переход receipt/reaper, а не работу persistent QI coordinator с реальным устройством. Графический демостенд не запускался: этап внутренний.

Предэтапный Office Git snapshot: `bc202faec23073817975a958878a9ab15bf72601`.

## Файлы

| Файл | Назначение | Строки; изменение этапа |
|---|---|---:|
| `src/kernel/core/platform_dma.gsl` | проверка QI receipt для owner teardown-pending `status 5` | 2872; +1/−0 |
| `tests/kernel/test_platform.py` | synthetic owner hold, timeout refusal, receipt и повторный reap | 2464; +9/−0 |
| `docs/stages/KERNEL_STAGE_850.md` | отчёт этапа | 33 |
| `docs/reports/control-center/DEV-04-DMA-QI-OWNER-RECEIPT-850.md` | отчёт карточки Control Center | 7 |
| `CHANGELOG.md` | история этапа 850 | 5410; +5/−0 |
| `docs/roadmap/KERNEL_ROADMAP.md` | текущая точка DEV-04 | 252; +0/−0 |
| `docs/roadmap/KERNEL_CHECKLIST.md` | этап 850; DEV-04 оставлен частичным | 1021; +1/−0 |
| `work/stage850-native-test.log` | вывод целевого теста; локальный рабочий журнал | 15 |
