# Этап 766 — DEV-04: гостевой DMA teardown с диапазонным снятием перед QI/WAIT

**Дата:** 28 ноября 2026 года  
**Статус:** узкий teardown-критерий принят; DEV-04 остаётся частичным.

## Что исправлено

Stage 765 добавил атомарное GSL-снятие смежного IOVA-диапазона, но первоначально потребовал флаг, означающий уже завершённую инвалидацию. Это противоречило гостевому VT-d lifecycle: mapping нужно удалить до queued invalidation, а физическую страницу нельзя освобождать до подтверждения QI/WAIT и снятия context.

Изменён контракт `dma_смежный_диапазон_отвязать`: действие принимает состояние/размер/дескриптор/владельца/IOVA/количество страниц. Оно требует карантинный домен, полностью проверяет leaf PTE и последовательность физического диапазона, затем очищает весь диапазон атомарно. Физическая база и права берутся из первой PTE и сверяются для каждой следующей.

В гостевой teardown-сценарий подключён этот GSL API. Порядок теперь: **Bus Master off → quarantine → PTE unmap → QI/WAIT → context detach → PMM release**. При ошибке QI/PTE/context teardown завершается fail-closed; IQE-вариант сохраняет PMM frame и quarantined context.

## Проверки

- Native focused lifecycle: `python tests/kernel/test_platform.py PlatformTests.test_pmm_dma_mapping_quarantine_unmap_and_return` — **1/1 PASS**. Проверены отказ активного домена, отсутствие частичной очистки при несовпадающей второй PTE, успешное снятие диапазона, запрет detach до WAIT и обнуление при повторной выдаче PMM.
- QEMU teardown: сборка `TEMP/stage766-vtd-dma-gsl-pmm-teardown`, режим `vtd-dma-gsl-pmm-teardown` — **PASS**. Гостевой журнал подтвердил GSL unmap, подтверждённый QI/WAIT, detach и освобождение target frame.
- QEMU отказ QI: сборка `TEMP/stage766-vtd-dma-gsl-pmm-iqe`, режим `vtd-dma-gsl-pmm-iqe` — **PASS**. Гостевой журнал подтвердил, что при IQE PMM frame удержан, домен остаётся в карантине.
- Образы: teardown SHA-256 `4087e8935d64aa8498df30e3bd3df859a239f3ddc88c752978c73bc04e2c84b7`; IQE SHA-256 `dadffdb182e7b640c10f056ffb2c474945d2d2fbbdcec2be061628d73306c3ea`.

## Границы результата

Это подтверждает только текущий однопроцессорный тестовый путь QEMU EDU/VT-d. DEV-04 не закрыт: отсутствуют production DMA buffer/IOVA allocator, общий lifecycle для произвольных устройств и multi-requester, прямой ITE timeout и физическая проверка. Полная K8-регрессия этим этапом не выполнялась.

## Снимок и изменённые файлы

Предэтапный Office Git snapshot: `c97db008b48204e306547372f8813bd5e1a1df6b`, ветка `backup/stage-snapshots`.

Файлы кода: `src/kernel/core/platform_dma.gsl`, `src/kernel/arch/x86_64/platform_codegen.py`, `tests/kernel/test_platform.py`. План и история обновлены в `CHANGELOG.md`, `docs/roadmap/KERNEL_ROADMAP.md`, `docs/roadmap/KERNEL_CHECKLIST.md`, а исходная формулировка Stage 765 уточнена в его отчёте. Полный перечень и line counts записаны в отчёте Control Center (материал в рабочем архиве).
