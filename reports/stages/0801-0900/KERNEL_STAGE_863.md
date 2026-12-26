# Этап 863 — разделение состояния планировщика и VT-d QI

**Статус: исправление и целевая проверка завершены; DEV-04 остаётся в работе.** Предэтапная Office Git точка создана и отправлена до правок: `a35d4d631bfe35ba8cbc29b50121f078c31cbdf4` (`backup/stage-snapshots`).

## Причина

`state+65512` одновременно использовался планировщиком как индекс активного потока и VT-d QI runtime как постоянное хранилище MMIO base. После переключения потока значение базы могло быть затёрто, поэтому поздний production `p_reap` рисковал не выполнить QI teardown. Предыдущие QEMU сценарии вызывали reaper до переключения потоков и не выявляли эту коллизию.

## Изменение

- Persistent VT-d base перенесён в незанятый слот `state+65528`; индекс потока остаётся в `state+65512`.
- QI reaper отрицательный сценарий очищает/восстанавливает отдельный слот базы, не затрагивая scheduler state.
- Active-owner DMA QEMU acceptance перед `p_end → p_reap` устанавливает `state+65512=1`, проверяет, что значение осталось 1 после QI WAIT и освобождения владельца, затем восстанавливает исходное значение.

## Проверки

- `python -m unittest tests.kernel.test_platform.PlatformTests.test_common_objects_and_devices` — PASS. Включены common platform checks и режим `GUSEVA_PLATFORM_DMA_REAPER_ONLY=1`; проверены отказ reaper без QI receipt, последующее восстановление с receipt и возврат ресурсов.
- EFI build `vtd-dma-edu-owner-active` — PASS, профиль сборки `network-pci-lease`, каталог `TEMP/stage863-active-thread-net`.
- Headless Intel q35/TCG QEMU, 128 МиБ, 1 CPU, `vtd-dma-edu-owner-active` — PASS; exit code 0, CPU остановлен по acceptance. Image SHA-256: `6a9990afeda5cc19f947f33f47b26934714e7eb1c51a6a9e852d4e538cf892c9`.
- Первая попытка с профилем `mouse-identify-transport` дошла до несвязанного PS/2 Identify failure/timeout. Повторена та же DMA-проверка на разрешённом профиле `network-pci-lease` и прошла. Первый timeout не считается PASS.
- Графический демостенд/экран не запускался и не оценивался.

## Границы результата

Этап устраняет выявленную порчу состояния и подтверждает active-owner DMA/reaper при thread index=1 в однопроцессорном Intel QEMU профиле. Он не реализует отсутствующий общий CPL3 DMA buffer allocate/map/unmap API, не проверяет физический NIC/IOMMU и не закрывает полную K8-регрессию. DEV-04 остаётся частичным.

## Файлы

| Файл | Назначение | Строк |
| --- | --- | ---: |
| `src/kernel/core/platform_dma.gsl` | Отдельный слот persistent VT-d base и корректная инъекция отсутствующей базы в отказной self-test | 3095 |
| `src/kernel/core/platform_acceptance.gsl` | Регрессия: сохранить thread index через production DMA reaper | 2527 |
| `docs/stages/KERNEL_STAGE_863.md` | Отчёт этапа | 27 |
| `docs/reports/control-center/DEV-04-QI-STATE-COLLISION-863.md` | Краткий отчёт для карточки DEV-04 | 8 |
| `CHANGELOG.md` | Запись этапа и проверок | +7 строк |
| `docs/roadmap/KERNEL_ROADMAP.md` | Актуальная точка плана | +2 / −1 строки |
| `docs/roadmap/KERNEL_CHECKLIST.md` | Актуальная точка и статус DEV-04 | +3 / −3 строки |

Число строк GSL приведено для полных файлов. Правка заменила пять обращений к слоту QI base и добавила проверку сохранения thread index. Предшествующие изменения в тех же рабочих файлах не включаются в этот этап.
