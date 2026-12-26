# Этап 894 — DEV-05: безопасный отзыв отдельного device lease

## Результат

Исправлен путь отзыва устройства у ещё работающего компонента. Syscall 29 теперь fail-closed проверяет DMA registry и запрещает освобождение device lease, если к этому generation-bound lease привязан DMA-домен в любом учитываемом состоянии: подготовка, активное отображение, quarantine, завершённая инвалидация или teardown. Ошибка проверки registry также не позволяет удалить lease.

При удалении IRQ lease ядро маскирует соответствующую линию. Если компонент ожидал именно удаляемый generation-bound IRQ handle, ожидание завершается `IPC_STALE` до очистки записи lease. Старый handle после отзыва не разрешается.

## Проверки

- `python -m unittest tests.kernel.test_platform.PlatformTests.test_common_objects_and_devices` — PASS. Компиляция GSL и native platform harness для 1/3/7/32 компонентов, включая syscall 29: удаление IRQ lease с ожидающим потоком, точный `IPC_STALE`, очистка активной записи ожидания и отказ старого handle. В этом запуске также PASS timer, wait-any и DMA reaper под-сценарии.
- `python -m unittest tests.kernel.test_platform.PlatformTests.test_dma_domain_lifecycle` — PASS. Удаление отклонено при подготовленном DMA-домене и сохраняет lease; повреждённый registry даёт fail-closed отказ и сохраняет lease; полный существующий набор DMA lifecycle/QI сценариев остаётся PASS.
- QEMU и физическое оборудование в этом этапе не запускались. Гостевой syscall 29 и detach сетевого интерфейса остаются необходимыми для полной приёмки DEV-05.

## Ограничения

DEV-05 не закрыт. Подтверждена нативная семантика отзыва и DMA-барьера; следующий этап должен проверить production syscall 29 в гостевой QEMU-сборке, в том числе успешное удаление не-DMA устройства, stale handle, ожидающий IRQ и отказ при DMA lease. Сетевой интерфейс требует отдельного подтверждения порядка остановки runtime и detach.

## Файлы

| Файл | Назначение | Строки |
|---|---|---:|
| `src/kernel/core/platform_core.gsl` | Маскирование IRQ и завершение точного ожидающего IRQ wait | 1,186; +15/−1 |
| `src/kernel/core/platform_runtime.gsl` | DMA registry/domain barrier для syscall 29 | 6,367; +32/−8 |
| `tests/kernel/test_platform.py` | Native проверки IRQ revoke и fail-closed DMA удаления | 3,327; +20/−4 |
| `docs/roadmap/KERNEL_CHECKLIST.md` | DEV-05 помечен частично реализованным | 1,070; +1/−1 |
| `docs/roadmap/KERNEL_ROADMAP.md` | Текущая точка этапа 894 и открытый следующий критерий | 320; +1/−0 |
| `CHANGELOG.md` | Запись результата этапа 894 и его ограничений | 5,878; +6/−1 |
| `docs/stages/KERNEL_STAGE_894.md` | Отчёт этого этапа | 32; новый |
| `docs/reports/control-center/DEV-05-DEVICE-REVOKE-894.md` | Краткая запись для Control Center | 7; новый |

Предэтапный резерв Office Git: `f5d9fd0f73111c299a45a05ca4afaddd42b72a86`.
