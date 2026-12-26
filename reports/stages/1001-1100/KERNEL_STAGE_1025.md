# Этап 1025 — DEV-04: current-tree K8 контрольная регрессия

## Итог

PASS: после этапов 998–1024 текущий исходник прошёл полный контрольный набор K8. DEV-04 остаётся открытым: физические NIC/IOMMU/VT-d QI на отдельном тестовом ПК не проверены; ПК пока недоступен.

## Проверки

- Compiler: `python -X utf8 -m unittest discover -s tests/compiler -v` — 41/41 PASS, 59,856 с.
- Kernel: `python -X utf8 -m unittest discover -s tests/kernel -v` — 166/166 PASS, 886,420 с. Включает SAFE-05 native fuzz (4096 итераций), IPC cancel, platform/device, DMA/QI, память и защиту.
- Integration: `python -X utf8 -m unittest discover -s tests/integration -v` — 26/26 PASS, 0,127 с.

## Найденные причины и исправления

Первая K8-проверка выявила несколько расхождений, не подтверждавших регрессию. Native access violation в IPC receive path были вызваны временными SAFE-09 диагностическими чтениями пользовательского виртуального адреса как host pointer. Эти прямые чтения удалены из `p_receive` и `p_wake`; буфер по-прежнему проходит проверку и перевод VA→кадр штатными функциями ядра.

Тестовая фикстура `test_platform.py` рассчитывала capability record по устаревшему шагу 48 байт; действующий `p_cap` использует 56 байт. В SAFE-05 фикстуре receive и payload-read запросы размещались по устаревшей базе 23552, тогда как `p_request` начинается с 24576. Исправлены только тестовые адреса; семантика syscall/IPC не менялась.

После этих правок целевая K8 повторена полностью и завершилась без ошибок.

## Ограничения

K8 подтверждает согласованность текущего host/native/integration набора, но не проверяет физическую сетевую карту, аппаратный IOMMU/VT-d и QI на физическом ПК. QEMU этапа 1024 не повторялся в этом этапе. DEV-04 и аппаратная приёмка остаются открытыми.

## Снимки и артефакты

- Предэтапный Office Git snapshot: `c58a4dbf95abdf6ac6b476e3383bb922dc8cd6e6`.
- Итоговые логи K8: `TEMP/stage1025-current-k8/compiler-rerun.err`, `kernel-rerun.err`, `integration-rerun.err`; стандартный вывод сохранён в соответствующих `.out`.
- Ранняя неуспешная попытка и диагностические логи сохранены рядом, не заменяют итоговый PASS.
- Во время обращения к `stage_backup.py --help` утилита восприняла `--help` как метку и создала дополнительный snapshot `81bc912e845793ee1098e697269c51893e266fd5`. Это избыточная промежуточная точка; корректный предэтапный snapshot выше.

## Файлы этапа

- Создан `docs/stages/KERNEL_STAGE_1025.md` — результат этапа.
- Создан `docs/reports/control-center/DEV-04-K8-REGRESSION-1025.md` — карточка результата и проверочные данные.
- Изменён `src/kernel/core/platform_core.gsl` — удалены небезопасные диагностические чтения user VA; относительно снимка этапа: +2/−22 строки.
- Изменён `tests/kernel/test_platform.py` — stride capability fixture исправлен 48→56; +1/−1 строка.
- Изменён `tests/kernel/test_process_policy.py` — две IPC fixture базы исправлены 23552→24576; +2/−2 строки.
- Изменены `CHANGELOG.md`, `docs/roadmap/KERNEL_ROADMAP.md`, `docs/roadmap/KERNEL_CHECKLIST.md` — добавлена запись этапа и актуализирована последняя точка.
- Созданы логи в `TEMP/stage1025-current-k8/`; компиляторные, kernel и integration итоговые логи фиксируют PASS. Полный каталог содержит также диагностические логи ранних попыток.

Строки документа: `KERNEL_STAGE_1025.md` — 42; отчёт Control Center — 39.
