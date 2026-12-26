# Этап 840 — DEV-04: DMA-домен через аренду PCI BAR

**Статус:** native kernel helper и целевой сценарий прошли; DEV-04 остаётся открытым.

## Изменение

Добавлен `dma_домен_по_аренде_устройства` в `src/kernel/core/platform_dma.gsl`. Он сначала разрешает полный generation-qualified device handle относительно владельца, затем проверяет активность lease, индекс и тип ресурса, kernel-recorded PCI identity, допустимый BAR и BDF. Только после этого ищет активный DMA-домен по точному owner+BDF. Отозванная аренда, чужой владелец, другой BDF и неверный BAR возвращают отказ.

Проверка не принимает BDF из CPL3-профиля как основание DMA: используется PCI identity, связанная ядром с ресурсом BAR при регистрации. Это строит недостающую связь между device lease и уже существующим owner/BDF domain resolver.

## Проверка

`python -X utf8 -m unittest tests.kernel.test_platform.PlatformTests.test_dma_domain_lifecycle` — **PASS**, 1/1 за 18.887 с. Нативный тест проверил совпадающую BAR-аренду и отказы для foreign owner, несовпадающего BDF, BAR index 6 и отозванной аренды; ранее существующие DMA multi-requester/QI проверки также прошли в том же адресном тесте.

GUI, Dev Shell, ядро и QEMU не запускались. Это native GSL/fake-MMIO проверка, не production DMA mapping и не проверка физического устройства.

## Границы

Resolver пока не подключён к CPL3 DMA map/unmap syscall, постоянному VT-d/QI runtime и реальному драйверу. Повторный запуск адресного сценария не является полной K8-регрессией. DEV-04 остаётся частично реализованным и открытым.

Предэтапный Office snapshot: `d441bed096c972dd7cea710e6a83deb2fca4554f`.

## Файлы

| Файл | Назначение | Строки; изменение относительно snapshot |
|---|---|---:|
| `src/kernel/core/platform_dma.gsl` | связывает device lease с активным доменом | 2565; +32 |
| `tests/kernel/test_platform.py` | проверяет привязку и fail-closed случаи | 2310; +22 |
| `docs/stages/KERNEL_STAGE_840.md` | отчёт этапа | 21 |
| `docs/reports/control-center/DEV-04-DMA-LEASE-BINDING-840.md` | история карточки DEV-04-660 | 6 |
| `CHANGELOG.md` | результат этапа | обновлён |
| `docs/roadmap/KERNEL_ROADMAP.md` | текущая точка | обновлена |
| `docs/roadmap/KERNEL_CHECKLIST.md` | актуальное состояние DEV-04 | обновлён |


