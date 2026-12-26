# Этап 830 — DEV-04: реестр DMA-доменов не пересекает VT-d MMIO

**Результат:** PASS для Native-проверки нового отказа и штатного Intel q35/TCG QEMU пути. Карточка `DEV-04-660` остаётся в работе.

## Резерв и риск

- Предэтапный Office Git snapshot: `c013df5c3d5153efd243170de39c6b2d1dd27051` (`office/backup/stage-snapshots`); отправка и remote tip подтверждены до изменения исходников.
- После этапа 829 QI ring и completion проверялись на alias с VT-d MMIO, но диапазон реестра DMA-доменов в active Device-TLB action не проверялся относительно страницы регистров. Такой alias мог направить чтение и обновление реестра в MMIO.

## Изменение

- До `dma_домен_владелец_проверить` GSL проверяет ненулевой выровненный адрес реестра, размер `128..1 048 576` байт, кратность 8, отсутствие переполнения адреса конца и непересечение диапазона с 4-КиБ страницей VT-d MMIO.
- Native lifecycle harness проверяет отказ для переполняющегося адреса реестра и создаёт валидную активную запись домена в тестовой MMIO-странице для двух alias-сценариев: реестр целиком внутри страницы и диапазон, пересекающий её край. Все отказы сохраняют MMIO, QI ring, completion и независимый реестр.

## Проверки

- `python -m py_compile tests/kernel/test_platform.py` — PASS.
- `python -m unittest tests.kernel.test_platform.PlatformTests.test_dma_domain_lifecycle -v` — PASS; 14 invalid preflight случаев (13 предыдущих плюс overflow), полный/частичный state-to-MMIO alias, проверки stage 827–829 и multi-requester lifecycle.
- Свежая сборка: `python tools/host/build.py --out work/stage830-dma-registry-mmio/qemu-active-map --iommu-test vtd-context-gsl-device-tlb-active-map` — PASS.
- Intel q35/TCG headless QEMU active-map — PASS: GSL активная Device-TLB + WAIT транзакция завершилась; `TE=1`, `QIES=1`, ITE/IQE чисты. UART/GUP1 exit `7301`, IPC outstanding `0`, observer issues пусты. QEMU проверяет штатный путь, а не новую alias-ветку отказа; отказ проверен Native.
- Образ: 17 825 792 байта, SHA-256 `af5228b95239b6498ff86cd5c8725c0796a577ec4d6e642e5575211a1ee84c06`. EFI: 2 192 384 байта, SHA-256 `9d0c976e418533dae26c165aac8f8148d6894eb94fb1034e932b82a2a0052663`.

## Границы результата

Это проверка сериализованного однопроцессорного test/bootstrap пути. Этап не подтверждает production QI service, физическую DMA/NIC, SMP или полную K8-регрессию и не закрывает DEV-04. Dev Shell и GUI не запускались.

## Файлы

- Изменены относительно предэтапного snapshot: `src/kernel/core/platform_dma.gsl` (+7/−0 строк), `tests/kernel/test_platform.py` (+33/−2 строки), `CHANGELOG.md` (+7/−0), `docs/roadmap/KERNEL_ROADMAP.md` (+2/−1), `docs/roadmap/KERNEL_CHECKLIST.md` (+3/−1). Точные размеры и SHA-256 приведены в инвентаре (материал в рабочем архиве).
- Созданы: этот отчёт, отчёт Control Center (материал в рабочем архиве), инвентарь и Native/build/QEMU логи под `work/stage830-dma-registry-mmio/`.
- Обновлены `CHANGELOG.md`, `docs/roadmap/KERNEL_ROADMAP.md`, `docs/roadmap/KERNEL_CHECKLIST.md`; численные дельты этих документов включены в инвентарь после проверки относительно snapshot.
