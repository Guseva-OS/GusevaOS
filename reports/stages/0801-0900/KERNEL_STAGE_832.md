# Этап 832 — DEV-04: гостевой отказ DMA/MMIO alias

**Результат:** PASS для обеих гостевых alias-веток и штатного Intel q35/TCG Device-TLB пути. Карточка `DEV-04-660` остаётся в работе.

## Резерв и изменение

- Предэтапный Office Git snapshot `4135add678a183c15f246d9ca815ed8217a16e1c` создан и отправлен в `office/backup/stage-snapshots` до изменения исходников; remote tip подтверждён.
- В QEMU active-map профиле добавлены два отказных вызова GSL active Device-TLB action: registry целиком внутри VT-d MMIO-страницы и диапазон registry, который пересекает её границу.
- Перед каждым вызовом устанавливаются sentinel-значения QI-слотов и completion, сохраняются IQH/IQT/GSTS/FSTS; после отказа все эти значения должны совпасть. Затем сценарий запускает штатную Device-TLB + WAIT транзакцию.
- QEMU acceptance требует оба новых гостевых PASS-маркера до маркера успешной штатной транзакции и записывает результат `dma_registry_mmio_aliases_rejected_before_state_access`.

## Проверки

- `python -m py_compile src/kernel/arch/x86_64/platform_codegen.py tools/host/qemu_acceptance.py` — PASS.
- Свежая сборка `python tools/host/build.py --out work/stage832-dma-registry-mmio-qemu/qemu-active-map --iommu-test vtd-context-gsl-device-tlb-active-map` — PASS.
- Intel q35/TCG headless QEMU acceptance — PASS. Гость отверг полный alias и пересечение края страницы до доступа к registry; оба раза сохранил QI/MMIO контрольные значения. После отказов штатная active-map транзакция завершилась: `TE=1`, `QIES=1`, ITE/IQE clear, completion `0x51490002`.
- Machine report подтверждает `dma_registry_mmio_aliases_rejected_before_state_access: true` и `device_tlb_wait_completed: true`.

## Границы результата

Подэтап проверяет два синтетических адресных сценария на Intel VT-d модели QEMU в сериализованном UP test/bootstrap профиле. Он не подтверждает физическое VT-d/DMA, NIC, production QI, SMP или полную K8-регрессию и не закрывает DEV-04. Dev Shell и графическая оболочка не запускались.

## Файлы и доказательства

- Изменены: `src/kernel/arch/x86_64/platform_codegen.py`, `tools/host/qemu_acceptance.py`, `CHANGELOG.md`, `docs/roadmap/KERNEL_ROADMAP.md`, `docs/roadmap/KERNEL_CHECKLIST.md`.
- Созданы: этот отчёт, отчёт Control Center (материал в рабочем архиве), логи и QEMU-артефакты под `work/stage832-dma-registry-mmio-qemu/`.
- Точные строки, байты и SHA-256 приведены в инвентаре этапа (материал в рабочем архиве).
