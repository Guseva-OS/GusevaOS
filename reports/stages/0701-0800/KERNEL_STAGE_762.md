# Этап 762 — DEV-04: непрерывное выделение кадров PMM для DMA

**Дата:** 28 ноября 2026 года  
**Результат:** PASS для ограниченного механизма PMM contiguous allocation в native harness и QEMU.  
**Статус DEV-04/UI-09:** остаются частичными.

## Изменение

Добавлено действие GSL `pmm_выделить_смежные_ниже`: оно ищет непрерывный набор физических кадров ниже исключающего адресного предела, проверяет набор до изменения bitmap и только после полного успешного поиска помечает и обнуляет все кадры. Допустимы выровненный предел выше 1 МиБ и не выше 4 ГиБ, число страниц — от 1 до 64. Действие выделяет только кадры PMM; оно не создаёт IOVA mapping и не включает DMA-устройство.

## Проверки

1. `python -m unittest tests.kernel.test_platform.PlatformTests.test_pmm_contiguous_dma_allocator -v` — PASS 1/1. Проверены некорректные пределы и размеры без изменения состояния, выделение двух contiguous страниц ниже cap, обнуление, bitmap/accounting, отказ на фрагментированном диапазоне без частичной мутации и освобождение.
2. После окончательных изменений GSL выполнена свежая сборка `python tools/host/build.py --out TEMP/stage762-contiguous-qemu --memory-test` — PASS. EFI: 1 522 176 байт, SHA-256 `aa2921f8884275babdfa509e442d252c5bceee1447235a23d6ee0fdeb5546b28`; образ: 17 825 792 байта, SHA-256 `c3f48d0022a96957770fcadc12e9ec91782fcb0a7877045354cad54042ebac5b`.
3. `python tools/host/pmm_dma_guest_acceptance.py --build TEMP/stage762-contiguous-qemu --timeout 60` — PASS на QEMU 11.1.0, q35/TCG, 128 МиБ, 1 CPU. Гость получил два смежных кадра от `0x10e000` до исключающей границы `0x110000`, ниже лимита 64 МиБ; проверил нулевое содержимое всех 8192 байт, bitmap, учёт и освобождение. QMP подтвердил итоговое состояние PMM. Полный stress PMM завершился до этого сценария.

Предэтапный Office Git snapshot: `e5fc1a3abf9311252ebde53d72b7253082507356` (`backup/stage-snapshots`).

## Созданные и изменённые файлы

- Создан `docs/stages/KERNEL_STAGE_762.md` — этот отчёт.
- Создан `docs/reports/control-center/DEV-04-PMM-CONTIGUOUS-ALLOCATOR-762.md` — краткий отчёт этапа для карточки, 12 строк.
- Создан `TEMP/stage762-artifact-inventory.md` — список файлов свежей сборки и проверок с размерами, 55 строк.
- Создан `TEMP/stage762-contiguous-qemu-build.log` — журнал свежей сборки, 240 строк.
- Созданы `CHANGELOG.md` (+6 строк), `docs/roadmap/KERNEL_ROADMAP.md` (+3/−1), `docs/roadmap/KERNEL_CHECKLIST.md` (+3/−2) обновлениями текущего этапа.
- В `src/kernel/core/kernel.gsl` добавлено 118 строк относительно предэтапного snapshot.
- В `tests/kernel/test_platform.py` добавлено 75 строк относительно предэтапного snapshot.
- В `tools/host/pmm_dma_guest_acceptance.py` добавлено 22 строки и удалено 4 относительно предэтапного snapshot.
- Fresh build создал 38 файлов в `TEMP/stage762-contiguous-qemu`; размеры перечислены в инвентаре. Самые существенные: `BOOTX64.EFI` — 1 522 176 байт, `guseva-p0.img` — 17 825 792 байта, `kernel.generated.c` — 11 793 697 байт, `kernel.obj` — 1 477 031 байт; гостевые QMP captures — 8192, 4096 и 262 144 байта.

## Границы результата

Это проверка непрерывного выделения и очистки кадров PMM, а не работающего DMA: профиль не назначает VT-d requester, не включает Bus Master и не передаёт данные устройству. Производственный DMA-ring lifecycle, физическая NIC, гостевой ITE/timeout и полная K8-регрессия остаются открытыми. Поэтому DEV-04/UI-09 не закрываются.
