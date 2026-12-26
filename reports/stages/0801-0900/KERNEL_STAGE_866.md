# Этап 866 — DEV-04: отказ принятия QI-квитанции после E1000 TX

**Статус: PASS, критерий ограниченного этапа подтверждён 30 ноября 2026 года.** DEV-04-660 остаётся в работе: тест не моделирует аппаратный VT-d ITE и не закрывает физическую NIC/IOMMU или K8.

**Предэтапный Office Git snapshot:** `e8854c0dbf1478db2d702fdb53216abb09d49c01`.

## Цель и результат

Проверить production DMA teardown после уже состоявшейся передачи E1000: остановить requester, выполнить настоящий Device-TLB invalidation и QI WAIT, затем намеренно отклонить принятие корректной квитанции на acceptance-only границе. При отказе pin/domain должны остаться доступны для безопасного повтора; TX descriptor нельзя отправлять повторно.

- CPL3 syscall 95 вернул последовательность `IPC_STALE` для устаревшего handle, `IPC_DENIED` для однократного отказа квитанции, `0` при повторе тем же pin handle и `IPC_STALE` для повторного unmap.
- В отчёте QEMU указано `PASS_SYNTHETIC_RECEIPT_REFUSAL`: pin удержан до retry, retry успешен, `tx_descriptor_resubmitted=false`.
- Это **не аппаратный ITE/FSTS**. К моменту тестового отказа реальный QI WAIT и проверка receipt уже завершились успешно; аппаратный FSTS оставался чистым. Тестируется безопасное удержание владения при отказе публикации/принятия receipt, а не реакция VT-d на физический fault.
- Независимый QEMU `filter-dump` сохранил ровно один кадр: 60 байт, EtherType `0x88b5`, подпись `GUSEVA865-PRODUCTION-DMA-TX`.

## Проверки

- Две свежие EFI-сборки успешны: Intel QI fault-профиль SHA-256 `9f5a7e500c3922490def9fcc7c3ee2c32e092e739d36a2f2b1a01bbb55580e30`; отдельный no-IOMMU профиль без fault-теста SHA-256 `7912ab71fb5aab7406408cdf7aeec56040aa3fca8a1d6d72f69cee001ed28f34`.
- Headless QEMU 11.1, q35/TCG, 128 МиБ, 1 CPU: Intel-профиль и отдельный no-IOMMU профиль — boot/platform acceptance PASS; ядро в обоих сценариях штатно остановлено.
- Intel отчёт подтвердил syscall 95, requester quiesce, exact IOVA unmap, QI WAIT, удержание pin до повтора и ровно один кадр. No-IOMMU отчёт подтвердил fail-closed: DMA pin/domain отклонены, E1000 TX ring не затронут, пакет не отправлялся.
- Адресный native тест `tests.kernel.test_platform.PlatformTests.test_common_objects_and_devices`: 1/1 PASS; включая проверку платформенных объектов, ресурсов и IRQ lifecycle.

## Отдельно о приложенном IRQ-08 журнале

Файл вложения создан 29 ноября и не относится к свежей Stage 866 сборке. В `GUSEVA_TRACE` 63 события, `dropped_events=0`: пять кликов прошли host queue и получили QMP acknowledgement; все пять немедленных screendump-кадров имеют `changed_pixels=0`. Источники трассы — только host/Dev Shell/QMP, событий `guest.kernel`, драйвера, IPC и приложения нет. UART-фрагмент содержит 49 доставок IRQ и 147 чтений байта данных — три байта на доставку, что согласуется с PS/2 пакетами мыши; статусный порт прочитан 148 раз, ACK отмечен 50 раз. Следовательно, host→QEMU и гостевой IRQ/data activity видны, но конкретный клик нельзя проследить до IPC/окна приложения; сбой находится после подтверждения QMP, точный следующий участок журналом не установлен. Старое `IOAPIC mask readback=1` — булев результат проверки совпадения записи с readback, не raw mask bit; код на snapshot `e8854c0d` уже подписывал его `mask readback matched=`, поэтому оснований считать, что IOAPIC остался замаскированным, нет. Этот отдельный пробел трассировки не меняет статус IRQ-08 и не является доказательством сетевого этапа.

## Ограничения

Один CPU и виртуальный E1000e в QEMU TCG. Не подтверждены аппаратный ITE/FSTS, физическая NIC/IOMMU, SMP и полная K8-регрессия. DEV-04-660 остаётся открытой карточкой.

## Файлы этапа

Дельты исходников указаны относительно предэтапного snapshot `e8854c0d`; строковые изменения учитывают смысловое содержимое, без нормализации line-ending как массового изменения.

| Файл | Назначение | Изменение / размер |
|---|---|---:|
| `src/kernel/core/platform_dma.gsl` | Отказ принятия receipt с сохранением pin до retry | +25 / −16 строк |
| `src/kernel/core/platform_runtime.gsl` | Сброс/повтор acceptance-only отказа в syscall 95 | +24 / −4 строки |
| `src/kernel/core/platform_acceptance.gsl` | Управление целевым профилем без перехвата production DMA | +26 / −15 строк |
| `src/drivers/platform_network_mmio.gsl` | CPL3-сценарий E1000 TX и повторного unmap | +20 / −3 строки |
| `tests/kernel/test_platform.py` | Актуализация native ABI/fixture | +8 / −8 строк |
| `tools/host/build_impl.py` | Имя профиля отказа в build manifest | +3 / −2 строки |
| `tools/host/qemu_acceptance.py` | QEMU acceptance, pcap и точная семантика receipt refusal | +33 / −12 строки |
| `TEMP/stage866-e1000-qi-refusal-final/`, `TEMP/stage866-e1000-qi-refusal-no-iommu/` | Intel QI refusal и no-IOMMU сборки/QEMU-артефакты | общий инвентарь (материал в рабочем архиве), 129 файлов |
| `docs/stages/KERNEL_STAGE_866.md` | Этот отчёт этапа | 51 строк |
| `docs/reports/control-center/DEV-04-E1000-QI-RECEIPT-REFUSAL-866-UPDATE-47.md` | Запись для истории карточки DEV-04 | 46 строк |
| `CHANGELOG.md` | История проекта | дополнено записью Stage 866 / UPDATE-47 |
| `docs/roadmap/KERNEL_CHECKLIST.md` | Текущая точка и отметка этапа 866 | +2 / −1 строки; всего 1039 |
| `docs/roadmap/KERNEL_ROADMAP.md` | Сводка текущей точки | +1 / −1 строка; всего 277 |

Подробная запись Control Center: UPDATE-47 (материал в рабочем архиве).
