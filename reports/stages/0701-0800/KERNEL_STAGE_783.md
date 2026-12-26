# Этап 783 — DEV-04: отказ Device-TLB при активном VT-d translation

Дата: 28 ноября 2026 года  
Предэтапный Office Git snapshot: `f091a24c962562ea473fcc03d6a9a0326848caf7`  
Control Center: `DEV-04-660`  
Результат: свежая сборка и Intel q35/TCG QEMU acceptance PASS; DEV-04 остаётся частичным.

## Цель

Повторить отказные проверки GSL Device-TLB после включения VT-d translation. Требование: неверные параметры отклоняются, не меняя sentinel-слот свободного descriptor, пока `TE=1` и `QIES=1`.

## Изменения и доказательства

- В профиле `vtd-context-gsl-device-tlb-active` серия из пяти проверок (чужой owner, устаревшее поколение handle, выровненность IOVA, выровненность output и output внутри DMA registry) повторяется после подтверждения `TE=1`/`QIES=1` и до публикации корректного Device-TLB descriptor.
- Host acceptance требует два маркера серии отказов, проверяет, что второй находится после `TE=1` и до успешного Device-TLB completion, а также сверяет QI ring snapshot с ожидаемой последовательностью.
- Свежая EFI-сборка: `build_status=success`, EFI 2,176,512 байт, SHA-256 `60d2d43ddca8ab1717ccffde367f778e43853a0d2506ae1d3726f710aa170669`.
- Intel q35/TCG QEMU acceptance PASS; 16 проверок, 128 МиБ, 1 CPU. Гостевой отчёт: `invalid_requests_preserved_descriptor_while_translation_active=true`; Device-TLB WAIT `0x51490002`; после очистки ATS и translation отключены, `TE=0`.
- Снимки QMP подтверждают GSL root/context и пустой second-level root (0 present entries). PCI Bus Master не включался; реальной DMA не было.

Артефакты и контрольные суммы — в инвентаре (материал в рабочем архиве).

## Границы результата

Проверен test-only сценарий QEMU q35/TCG на одном CPU с пустым second-level root. Этап не доказывает передачу DMA, физический ATS/NIC, ITE/timeout lifecycle, SMP безопасность или общую K8-регрессию. DEV-04 остаётся частичным.

## Файлы этапа и объём

Файлы этапа и их полный размер в строках на момент фиксации:

- Изменён: `src/kernel/arch/x86_64/platform_codegen.py` — 3,634 строк.
- Изменён: `tools/host/qemu_acceptance.py` — 5,848 строк.
- Создан: `docs/stages/KERNEL_STAGE_783.md` — 38 строк.
- Создан: `docs/reports/control-center/DEV-04-GSL-DEVICE-TLB-ACTIVE-REFUSAL-783.md` — 5 строк.
- Создан: `TEMP/stage783-vtd-device-tlb-active-refusal/stage783-artifact-inventory.md` — 17 строк.
- Изменён: `CHANGELOG.md` — 4,982 строк.
- Изменён: `docs/roadmap/KERNEL_CHECKLIST.md` — 961 строк.
- Изменён: `docs/roadmap/KERNEL_ROADMAP.md` — 203 строк.
- Результат и ход этапа записаны в карточке Control Center `DEV-04-660`; её состояние остаётся «в работе», поскольку родительский DEV-04 не закрыт.
