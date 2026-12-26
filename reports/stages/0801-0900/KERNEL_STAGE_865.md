# Этап 865 — DEV-04: передача Ethernet-пакета E1000 через production DMA

**Статус: PASS, критерий этапа выполнен 30 ноября 2026 года.** Общая карточка DEV-04-660 остаётся в работе: этот этап не закрывает физическую NIC/IOMMU и полную K8-регрессию.

**Предэтапный Office Git snapshot:** `094a2d44496d9e3bfc6c9aeb6f829ab421cf1614`.

## Цель

Подтвердить реальную передачу одного Ethernet-кадра из CPL3 через owner-bound pin, production VT-d domain и E1000 TX ring; получить независимый сетевой захват, затем безопасно остановить requester, дождаться QI WAIT и освободить pin.

## Реализация UPDATE-46

- `platform_network_mmio.gsl` формирует 60-байтовый кадр `EtherType=0x88b5`, подпись `GUSEVA865-PRODUCTION-DMA-TX`, и E1000 descriptor в закреплённой CPL3-странице. Адрес кадра в descriptor — `IOVA+64`, база TX ring — `IOVA`.
- Syscall 97 разрешает TDBAL только через непрозрачный pin handle текущих владельца и PCI lease. Поддельный handle отклоняется как `IPC_STALE` до MMIO. Разрешённая последовательность регистров проверяется readback.
- Syscall 98 включает PCI Bus Master лишь после проверки активного owner-bound VT-d domain и живого pin. После передачи syscall 95 останавливает requester, проверяет снятие Bus Master и PCIe Transactions Pending, завершает QI WAIT, снимает mapping и освобождает pin.
- Маркер acceptance-профиля 747 перенесён в `data+4072`: TX-дескриптор раньше затирал маркер в `data+24`, из-за чего передача уже происходила, но CPL3 syscall/exit evidence терялся и host acceptance зависал.
- QEMU host acceptance использует `filter-dump` для независимого pcap и проверяет кадр по длине, EtherType и подписи. Отчёт формирует разные scope для Intel VT-d и no-IOMMU профилей.

## Проверка

- Свежая EFI-сборка успешна; image SHA-256: `9cf974cdc0030876f958cb57f15a84f348495edd866ee6f1830e808c30ac0608`.
- Intel-профиль: QEMU 11.1, q35/TCG, 128 МиБ, 1 CPU — `boot-report.result=PASS`, `platform-report.result=PASS`, ядро остановилось штатно, faults=0.
- CPL3 TX: IOVA `0x101000`; TDBAL/TDBAH/TDLEN/TDH/TDT настроены и прочитаны обратно; descriptor DD установлен. Независимый pcap содержит один ожидаемый Ethernet-кадр, 60 байт, EtherType `0x88b5`.
- Teardown: PCI Bus Master выключен, PCIe Transactions Pending очищен, QI WAIT завершён, syscall 95 вернул успех для штатного unmap; устаревший pin после unmap и повторный unmap отклонены как `IPC_STALE`; production DMA reaper освободил домен и pin ledger.
- no-IOMMU-профиль той же сборки: QEMU acceptance PASS; pin/domain activation отклонена, TX-кольцо не затронуто, пакет не отправлялся.
- Итоговые отчёты: `Intel platform-report` (материал в рабочем архиве), `no-IOMMU platform-report` (материал в рабочем архиве), `pcap` (материал в рабочем архиве), `UART` (материал в рабочем архиве).

## Разбор приложенной IRQ-08 трассы

Приложенный `GUSEVA_TRACE` содержит 63 события, `dropped_events=0`. Пять кликов прослежены на стороне Dev Shell/QMP до доставки события устройству QEMU и последующего снимка экрана. В этой трассе нет событий источника `guest.kernel`, гостевого драйвера, IPC или приложения; поэтому она не доказывает полную цепочку IRQ → мышиный драйвер → IPC → рабочий стол. UART-фрагмент отдельно показывает PS/2 status/data чтения и ACK, но его нельзя связать с конкретным кликом через общий request/event ID. Это отдельное ограничение наблюдателя и не отменяет сетевой PASS этапа 865.

## Границы результата

Подтверждена передача через виртуальный E1000e в однопроцессорном QEMU TCG с Intel VT-d и безопасный отказ без IOMMU. Не подтверждены физическая NIC/IOMMU, SMP, аппаратные QI отказные ветви и полная K8-регрессия. Поэтому DEV-04-660 не закрывается.

## Связанные файлы

Подробная история этапа и ссылки на доказательства: UPDATE-46 (материал в рабочем архиве).
