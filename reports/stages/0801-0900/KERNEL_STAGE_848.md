# Этап 848 — DEV-04: остановка DMA при завершении владельца

**Статус:** целевой native lifecycle PASS; DEV-04 остаётся частичным.

## Результат

Исправлен порядок обработки DMA при завершении CPL3-компонента.

- Незадействованная резервация домена (`status 1`) снимается без QI только если в записи нет таблицы контекста, корневой таблицы и page-root metadata. Поколение слота сохраняется, счётчик освобождений увеличивается.
- Активный домен (`status 2`) переводится в quarantine (`status 3`) внутри `p_end`, до отзыва device lease. Это запрещает новые операции с доменом.
- `p_reap` удерживает владельца quarantine-домена до QI receipt; пустая pre-activation резервация больше не блокирует завершение компонента.
- Проверка статусов выполняется до чтения записей реестра; обработчик завершения продолжает сканирование после локального отказа, чтобы обработать остальные домены владельца.

## Проверка и границы

`python -X utf8 -m unittest tests.kernel.test_platform.PlatformTests.test_common_objects_and_devices` — **PASS**, 1/1 за 19.315 с. Общий platform lifecycle прошёл для 1/3/7/32 компонентов. Дополнительный native fixture проверил две ветви: status-1 домен без контекста освобождается и его владелец reap-ится; второй домен искусственно задан как status 2, `p_end` переводит его в status 3, а `p_reap` сохраняет владельца и домен без QI receipt.

Активная запись status 2 в fixture синтетическая: тест не выполнял активацию VT-d, передачу DMA, QI/MMIO или получение реальной квитанции. Это проверяет интеграцию переходов `p_end`/`p_reap` и fail-closed lifecycle, но не production QI runtime, освобождение DMA page tables/PMM frames, QEMU, физическое оборудование или полную K8-регрессию. GUI не запускался: этап менял внутренний lifecycle ядра.

Предэтапный Office snapshot: `d62bec9c1056accd42525b4218fbdf55d0b96f0c`.

## Файлы

| Файл | Назначение | Строки; изменение этапа |
|---|---|---:|
| `src/kernel/core/platform_dma.gsl` | безопасное снятие пустого reservation, карантин owner DMA при `p_end`, gate `p_reap` | 2849; +82/−14 |
| `src/kernel/core/platform_core.gsl` | вызов DMA stop helper при завершении компонента | 1172; +2 |
| `tests/kernel/test_platform.py` | два owner scenario: reservation release и active-domain quarantine/reap hold | 2453; +22/−10 |
| `docs/stages/KERNEL_STAGE_847.md` | уточнение, что этап 847 проверял status 1, а не активную DMA | 34; +4/−2 |
| `docs/reports/control-center/DEV-04-DMA-REAP-GATE-847.md` | уточнение уровня предыдущего native evidence | 8; +1/−1 |
| `docs/stages/KERNEL_STAGE_848.md` | отчёт этапа | 37 |
| `docs/reports/control-center/DEV-04-DMA-OWNER-STOP-848.md` | история карточки DEV-04 | 9 |
| `CHANGELOG.md` | история результата и поправка к evidence этапа 847 | 5390; +6/−1 |
| `docs/roadmap/KERNEL_ROADMAP.md` | актуальная точка разработки | 252; +1/−1 |
| `docs/roadmap/KERNEL_CHECKLIST.md` | история этапов и состояние DEV-04 | 1019; +4/−2 |
| `work/stage848-native-test.log` | сохранённый вывод целевой проверки; рабочий журнал локальный и не входит в Office snapshot | 15 |

