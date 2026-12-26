# Этап 838 — DEV-04: аудит runtime call path для QI

**Статус:** аудит выполнен; DEV-04 остаётся в работе и не принят.

## Подтверждённое состояние

- `dma_qi_async_wait_submit` существует в `platform_dma.gsl`, но поиск всех call sites показывает, что его вызывает только native harness; production caller отсутствует.
- `vtd_base` вычисляется локально в boot action `kernel.gsl`. Основной syscall dispatcher не хранит и не получает этот адрес как устойчивый runtime объект.
- `p_syscall` в `platform_runtime.gsl` имеет действующие device leases 21–29 и сетевые операции 85–91. В ABI нет операции DMA map/unmap/async invalidation; номер 92 и выше не описан и не реализован.
- `dma_state` — kernel registry для проверенных доменных механизмов, выделенный внутри manager state. Тестовые QI/root/context объекты, создаваемые в acceptance-профилях, сами по себе не образуют production runtime.

## Вывод и следующий шаг

Нельзя подключить submit helper к пользовательскому драйверу одной передачей указателя или прямым вызовом: диспетчер не имеет утверждённого DMA ABI, а device lease сейчас разрешает ограниченный I/O/MMIO доступ, не bus mastering. Следующий кодовый этап должен определить и реализовать owner- и generation-bound DMA mapping lifecycle на базе имеющейся device capability, с сохранением буферов до подтверждённого QI WAIT; только затем можно добавить persistent QI runtime state и подключить submit/poll.

Это архитектурный инвентарь существующего кода, не реализация DMA ABI и не основание закрывать DEV-04.

## Проверка

Проведён поиск call sites и сверка `p_syscall`, device lease handlers, `GUSEVA_SYSTEM_ABI.md`, boot-local `vtd_base` и DMA state initialization. Сборка, тесты, QEMU, ядро и GUI не запускались; исходники в этом подэтапе не менялись.

## Файлы

| Файл | Назначение | Строки |
|---|---|---:|
| `docs/stages/KERNEL_STAGE_838.md` | этот отчёт | 32 |
| `docs/reports/control-center/DEV-04-QI-RUNTIME-CALLPATH-838.md` | история карточки DEV-04-660 | 12 |
| `CHANGELOG.md` | факт аудита и открытая граница | обновлён |
| `docs/roadmap/KERNEL_ROADMAP.md` | текущая точка DEV-04 | обновлена |
| `docs/roadmap/KERNEL_CHECKLIST.md` | незакрытая работа DEV-04 | обновлён |

Предэтапный Office snapshot: `6cc17ef55bff5c2953be36cd205b400b0d491ae7`.
