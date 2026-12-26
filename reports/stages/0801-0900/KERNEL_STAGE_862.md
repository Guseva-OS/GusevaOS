# Этап 862 — DEV-04: аудит производственного пути DMA

**Статус: аудит завершён; DEV-04 остаётся в работе.** На этом этапе проверены call sites DMA, диспетчер CPL3 syscall, контракт ABI и cleanup в `p_reap`. Исходный код не менялся; сборка, тесты, QEMU и графический стенд не запускались.

## Вывод

Текущая реализация уже связывает owner-bound DMA cleanup с настоящим production lifecycle: `p_reap` вызывает `dma_владельца_очистить_перед_reap` до освобождения обычных страниц, полномочий и device leases. При незавершённом домене reaper удерживает очистку; для quarantined domain требуется проверенная аппаратная QI WAIT-квитанция. Этапы 859–861 подтвердили этот путь в Intel QEMU на EDU requester.

Однако DMA allocation/map/unmap пока не предоставлены обычному CPL3-драйверу как системный интерфейс. `dma_страницу_отобразить` и связанные mapping helpers вызываются из kernel/bootstrap и platform-acceptance путей. В `p_syscall` нет DMA map/unmap/allocate dispatch; ABI 86–91 покрывает публикацию сетевого профиля, чтение/подтверждение Ethernet очереди, передачу принятого кадра и ограниченный read-only MMIO32, но не разрешает DMA или Bus Master. Дополнительная проверка call sites показала, что `dma_страницу_отобразить_по_аренде` и `dma_домен_по_аренде_устройства` пока являются только подготовленными helpers без production caller; создание DMA-контекста и PT pool выполняется внутри kernel/platform-acceptance сценариев.

Следовательно, этап 861 подтвердил безопасный owner-bound EDU acceptance и production teardown, но это ещё не законченный общий контракт для драйвера NIC. Следующий технический пробел — ограниченный запрос DMA-буферов, привязанный к уже выданной PCI/device lease, с IOVA и правами, проверяемыми ядром, и отзывом через тот же owner `p_reap`. До определения и приёмки этого интерфейса нельзя выдавать текущий acceptance path за рабочую модель CPL3 NIC DMA.

## Состояние критериев DEV-04

- Подтверждены: PCI inventory и lease foundations, GSL VT-d mapping/QI primitives, отказные и quarantine сценарии, owner-bound domain registry, QI WAIT, teardown через `p_end → p_reap`, EDU RW DMA и RO protection fault под одним CPL3 owner.
- Не подтверждены: общий CPL3 DMA buffer API, привязка произвольного BAR lease к диапазону ресурса, физический NIC/IOMMU и полная K8-регрессия.
- GUI не открывался: графические изменения не входили в аудит ядрового DMA call path.

## Проверенные источники

- `src/kernel/core/platform_runtime.gsl`: `p_syscall` dispatch и последовательность `p_reap`.
- `src/kernel/core/platform_dma.gsl`: owner registry, DMA cleanup и QI receipt helpers.
- `src/kernel/core/kernel.gsl`, `src/kernel/core/platform_acceptance.gsl`: bootstrap/acceptance mapping call sites.
- `docs/sdk/GUSEVA_SYSTEM_ABI.md`: публичные сетевые syscalls 86–91 и ограничения DMA/device authority.
- Отчёты 859–861: headless Intel QEMU подтверждения owner lifecycle и fault path.

## Файлы этапа

| Файл | Назначение | Строк |
| --- | --- | ---: |
| `docs/stages/KERNEL_STAGE_862.md` | Аудит call path и граница подтверждённого DEV-04 | 42 |
| `docs/reports/control-center/DEV-04-DMA-CALL-PATH-AUDIT-862.md` | Краткая карточка результата для Control Center | 14 |

Изменённые файлы относительно предэтапного snapshot:

| Файл | Изменено строк |
| --- | ---: |
| `CHANGELOG.md` | +6 / −0 |
| `docs/roadmap/KERNEL_ROADMAP.md` | +2 / −1 |
| `docs/roadmap/KERNEL_CHECKLIST.md` | +4 / −2 |

**Предэтапный snapshot:** `e09ac70c1f3698868fd992653b02eabd6baf1391`.
