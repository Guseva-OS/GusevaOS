# Этап 895 — DEV-05: гостевая QEMU-приёмка syscall 29

**Статус: PASS в заявленном объёме. DEV-05 остаётся частичным.**

## Результат

Гостевой профиль `ожидание-многих` подтвердил рабочий путь отзыва device lease в syscall 29 после исправления сетевого detach. Если в ядре уже есть IPv4 interface registry, detach для lease, который не принадлежит сетевому интерфейсу, закономерно возвращает `IPC_STALE`; этот исход означает «нет связанного интерфейса», а не ошибку отзыва device lease. Старое условие принимало логически невозможное сочетание `detached_interface == 0` и `detached_interface == IPC_STALE`, поэтому lease не удалялся.

После исправления гостевой профиль прошёл штатно. Отчёт фиксирует два CPL3-компонента, оба завершились с `progress=5`, `faults=0`; живых device leases, IPC-запросов, полномочий и объектных ссылок после очистки не осталось; возвращено 52 страницы. Гостевые маркеры `S491PASS`, `S492PASS`, `S493PASS` и `SAFE04_IRQ_REVOKE_PASS` присутствуют.

Host-проверка PMM также исправлена: профиль `ожидание-многих` создаёт runtime allocations, поэтому его bitmap и число живых страниц должны проверяться в режиме runtime allocations. До этого host acceptance ошибочно сравнивал его как загрузку без runtime allocations и отклонял корректный гостевой запуск.

## Проверки

- `python -X utf8 tools/host/build.py --out TEMP/stage895-device-revoke-acceptance --platform-case ожидание-многих` — PASS.
- `python -X utf8 tools/host/qemu_acceptance.py --build TEMP/stage895-device-revoke-acceptance` — PASS. QEMU 11.1.0, q35/TCG, 128 МиБ, 1 CPU; образ SHA-256 `0bd02d69c2146c8d38d1fa01b01431e491bf25ca4f70bdd3d2648d80d6f73bc4`.
- `python -m unittest tests.kernel.test_platform.PlatformTests.test_common_objects_and_devices` — PASS.
- `python -m unittest tests.kernel.test_platform.PlatformTests.test_dma_domain_lifecycle` — PASS.
- `git diff --check e8121eb73f4c0325c87b6bde6f235f03d05468c1 -- src/kernel/core/platform_runtime.gsl tools/host/qemu_acceptance.py` — PASS.

## Границы

QEMU этого этапа работал без IOMMU: он не подтверждает гостевой отказ syscall 29 при активном DMA-домене. Проверка DMA-барьера остаётся подтверждённой native-сценариями этапа 894 и DMA lifecycle harness; её гостевой сценарий открыт. Отдельное снятие lease у реального сетевого интерфейса и физическая NIC-приёмка также не выполнялись. Поэтому DEV-05 не закрывается.

## Изменённые и созданные файлы

| Файл | Назначение | Строки |
|---|---|---:|
| `src/kernel/core/platform_runtime.gsl` | Принять результат сетевого detach `0` или `IPC_STALE`, затем отзывать lease | 6,332; +1/−1 |
| `tools/host/qemu_acceptance.py` | Сверять runtime PMM для профиля с двумя CPL3-компонентами | 6,777; +1/−1 |
| `docs/roadmap/KERNEL_CHECKLIST.md` | Обновить DEV-05, оставить частичным и записать остаток | 993; +2/−2 |
| `docs/roadmap/KERNEL_ROADMAP.md` | Установить этап 895 текущей точкой | 221; +2/−2 |
| `CHANGELOG.md` | Добавить запись этапа 895 | 4,009; +6/−0 |
| `docs/stages/KERNEL_STAGE_895.md` | Этот отчёт этапа | 27; новый |
| `docs/reports/control-center/DEV-05-QEMU-REVOKE-895.md` | Краткая карточка результата для Control Center | 3; новый |

Предэтапный резерв Office Git: `e8121eb73f4c0325c87b6bde6f235f03d05468c1`.
