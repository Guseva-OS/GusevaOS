# Этап 763 — DEV-04: смежное отображение PMM в диапазон IOVA

**Дата:** 28 ноября 2026 года  
**Результат:** PASS для ограниченного GSL-механизма в native harness и Intel QEMU-профиле.  
**Статус DEV-04/UI-09:** остаются частичными.

## Изменение

Добавлено действие `dma_смежный_диапазон_отобразить`. Оно отображает от 1 до 64 смежных физических страниц в IOVA в пределах одной таблицы листьев (2 МиБ). Перед публикацией проверяются владелец DMA-домена, выравнивание и границы адресов, права, неперекрытие памяти кадров/таблиц/реестра, соответствие пути root/context, а также все PTE диапазона. Если слот занят или диапазон пересекает границу таблицы листьев, действие отказывает до первой мутации. Только после полного предварительного прохода оно публикует недостающие родительские записи и все leaf-записи.

Гостевой профиль Stage 763 выделил два кадра PMM ниже 64 МиБ и отобразил их только для чтения по IOVA `0x07000000`. Повторная конфликтующая карта не заменила существующие PTE.

## Проверки

1. `python -m unittest tests.kernel.test_platform.PlatformTests.test_pmm_dma_mapping_quarantine_unmap_and_return -v` — PASS 1/1. Проверены двухстраничное отображение, отказ при конфликте во втором PTE без частичной записи, отказ при переходе через границу таблицы, запрет unmap активного домена, карантин/инвалидация, снятие обеих страниц, освобождение и обнуление при повторном использовании.
2. `python -m py_compile tools/host/qemu_acceptance.py` — PASS.
3. Свежая сборка `python tools/host/build.py --iommu-test vtd-dma-gsl-pmm --platform-case 'рабочий-стол' --out TEMP/stage763-pmm-range-iova` — PASS: 9 платформенных компонентов; EFI 2 126 336 байт, SHA-256 `9d564a41c5265fc743291d08c7087b12876defed891a08e3575be9852e1e7230`; образ 17 825 792 байта, SHA-256 `1c2b087807fa9daa5c9111d887bbf90de003e16dcffeeedc77970773ce2b4c19`.
4. `python tools/host/qemu_acceptance.py --build TEMP/stage763-pmm-range-iova --iommu-profile intel --timeout 60 --ram 128` — exit code 0, QEMU 11.1 q35/TCG, 128 МиБ, 1 vCPU. Гостевые маркеры и QMP независимо подтвердили кадры `0x0010f000` и `0x00110000`, нулевые 8192 байта, bitmap обоих кадров, PMM accounting и leaf PTE `0x0010f005`/`0x00110005`. Test profile оставил VT-d translation и PCI Bus Master выключенными.

Предэтапный Office Git snapshot: `96fb357a3cbc7e4cdd36bb2064023bd5b98dcf8b` (`backup/stage-snapshots`).

## Созданные и изменённые файлы

- Создан `docs/stages/KERNEL_STAGE_763.md` — этот отчёт, 34 строки.
- Создан `docs/reports/control-center/DEV-04-PMM-RANGE-IOVA-763.md` — краткий отчёт для карточки Control Center, 12 строк.
- Создан `TEMP/stage763-artifact-inventory.md` — перечень 100 файлов сборки и проверок, 122 строки.
- Созданы `TEMP/stage763-pmm-range-iova-native-test.log` (7 строк) и `TEMP/stage763-pmm-range-iova-qemu.log` (573 строки) — сохранённые результаты native и QEMU-проверок.
- Созданы сборочные и QMP-артефакты в `TEMP/stage763-pmm-range-iova`; их размеры перечислены в инвентаре.
- Обновлены `CHANGELOG.md`, `docs/roadmap/KERNEL_ROADMAP.md` и `docs/roadmap/KERNEL_CHECKLIST.md`; отметка принятия DEV-04/UI-09 не менялась.
- Относительно предэтапного snapshot: `src/kernel/core/platform_dma.gsl` +966 строк; `src/kernel/core/kernel.gsl` +27/−15; `tests/kernel/test_platform.py` +34/−23; `tools/host/qemu_acceptance.py` +26/−16.

## Границы результата

Это проверка подготовки многостраничной DMA-карты, а не передача данных сетевой карте. Гостевой профиль не включает перевод VT-d, Bus Master или реальную DMA. Не подтверждены NIC RX/TX, физическое устройство и полная K8-регрессия; DEV-04/UI-09 остаются частичными.
