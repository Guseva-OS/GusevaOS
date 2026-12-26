# Этап 847 — DEV-04: DMA-барьер в `p_reap`

**Статус:** целевая нативная проверка PASS; DEV-04 остаётся частичным.

## Результат

`p_reap` теперь проверяет kernel-owned реестр DMA-доменов для завершаемого владельца. Домен без подтверждённой QI-квитанции блокирует дальнейшее освобождение компонента. Домен со статусом 4 проходит supervisor cleanup через generation-bearing handle и владельца; ошибка cleanup также удерживает компонент. Так запрет доступа к компоненту уже не приводит к освобождению его объектов раньше подтверждённой остановки DMA.

Указатель реестра передаётся через kernel state slot 65504 и указывает на область `manager_state + 278528` размером 16384 байта. Нулевой указатель сохраняет прежнее поведение для конфигураций без DMA registry.

## Проверка и границы

`python -X utf8 -m unittest tests.kernel.test_platform.PlatformTests.test_common_objects_and_devices` — **PASS**, 1/1 за 19.430 с. Включены общий native platform lifecycle для 1/3/7/32 компонентов и отдельный сценарий: зарегистрированный домен до активации IOMMU (status 1) остаётся в реестре, `p_reap` сохраняет завершённый слот компонента и не освобождает домен, пока QI receipt отсутствует.

**Уточнение после проверки статусов:** тестовый setup вызывал регистрацию домена, но не активацию IOMMU. Поэтому он подтвердил удержание зарезервированной записи без receipt, а не активную DMA-передачу и не реальный IOMMU teardown.

Это Native Windows/Clang harness, не QEMU и не физическая DMA-проверка. Этап подтверждает fail-closed барьер для активного домена и вызов reaper helper в `p_reap`; он не доказывает production запуск QI, выдачу receipt из реального устройства, освобождение DMA page tables/PMM frames либо завершение полного teardown. К8-регрессия остаётся открытой. Графический демостенд не запускался: выполнялась работа над внутренним механизмом ядра.

Предэтапный Office snapshot: `087c4c5cee5f51c110e1bd3ea78c928eff98b21b`.

## Файлы

| Файл | Назначение | Строки; изменение в этапе |
|---|---|---:|
| `src/kernel/core/platform_dma.gsl` | проверка доменов владельца и cleanup только после QI receipt | 2781; +25 |
| `src/kernel/core/platform_acceptance.gsl` | публикация kernel-owned DMA registry в state slot 65504 | 1966; +3/−1 |
| `src/kernel/core/platform_runtime.gsl` | DMA cleanup gate в `p_reap` | 5166; +6/−3 |
| `tests/kernel/test_platform.py` | реальный `p_end`/`p_reap` refusal-сценарий с активным доменом | 2441; +22/−2 |
| `docs/stages/KERNEL_STAGE_847.md` | отчёт этапа | 31 |
| `docs/reports/control-center/DEV-04-DMA-REAP-GATE-847.md` | запись в историю карточки DEV-04 | 8 |
| `CHANGELOG.md` | история результата | 5385; +5 |
| `docs/roadmap/KERNEL_ROADMAP.md` | актуальная точка разработки | 252; +1/−1 |
| `docs/roadmap/KERNEL_CHECKLIST.md` | обновлённое состояние DEV-04 | 1017; +2/−2 |

