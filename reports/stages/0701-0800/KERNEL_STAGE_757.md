# Этап 757 — DEV-04: PMM-кадр в GSL IOVA mapping в госте

**Дата:** 27 ноября 2026 года  
**Результат:** PASS для тестового QEMU/QMP-сценария; DEV-04 и UI-09 остаются частичными.

## Результат

Добавлен отдельный `--iommu-test vtd-dma-gsl-pmm` профиль. В нём ядро готовит тестовый requester context, после инициализации PMM выделяет настоящий нулевой кадр ниже эксклюзивной границы 64 МиБ и отображает его в IOVA `0x07000000` с правом только чтения. GSL проверяет физический адрес, выравнивание, bitmap и accounting PMM, descriptor/domain ownership и ожидаемую leaf-запись. Конфликтующее повторное отображение того же IOVA с другим физическим адресом и RW-правом отклоняется; исходная leaf-запись не меняется.

QMP независимо прочитал root/context tables, всю цепочку second-level page tables, кадр, bitmap и счётчики PMM. Проверены leaf `0x000000000010f005`, обнулённое содержимое кадра и баланс `free + live = total`. Результат записан в `TEMP/stage757-pmm-gsl-v2/iommu-discovery-intel-report.json`. Гостевой журнал дошёл до `KERNEL: ready`.

## Команды воспроизведения

```powershell
python tools/host/build.py --iommu-test vtd-dma-gsl-pmm --platform-case 'рабочий-стол' --out TEMP/stage757-pmm-gsl-v2
python tools/host/qemu_acceptance.py --build TEMP/stage757-pmm-gsl-v2 --iommu-profile intel --timeout 60 --ram 128
```

## Проверки

- Fresh EFI build: **PASS**, 2 112 000 байт; образ SHA-256 `394d2bdb279bf36bc72a532674282928a2d3551a97a8393ed4eba51772dc1d52`.
- QEMU/QMP: **PASS**, профиль Intel VT-d, q35/TCG, 128 МиБ, 1 vCPU; frame `0x0010f000`, limit `0x04000000`, IOVA `0x07000000`, leaf `0x0010f005`.
- PMM bitmap показывает выделенный кадр; page accounting сходится; QMP подтвердил root, context, полный page-walk и содержимое кадра.
- Безопасная граница сценария подтверждена: VT-d Translation Enable = off, PCI Bus Master = off.

## Ограничения

Это test-only GSL mapping и проверка отображения кадра, а не реальный доступ устройства к памяти. Этап не проверяет включение translation, выдачу Bus Master, DMA-транзакции, production pin/lease, unmap/teardown, восстановление после таймаута/IQE, NIC RX/TX, физическое устройство или полную K8/SMP-регрессию. Выделенный кадр намеренно остаётся занятым на время mapping; безопасное снятие отображения и возврат кадра остаются следующей незакрытой частью DEV-04. UI-09 также не закрыт.

**Предэтапный Office Git snapshot:** `0ff066cce5b210ec26de2258774d684989514801` (`backup/stage-snapshots`).

## Файлы и артефакты

Инвентарь изменённых файлов с назначением, количеством строк и размером: инвентарь этапа (материал в рабочем архиве). Build, QEMU/QMP JSON/logs, экран и бинарные QMP-снимки находятся в `TEMP/stage757-pmm-gsl-v2/`.
