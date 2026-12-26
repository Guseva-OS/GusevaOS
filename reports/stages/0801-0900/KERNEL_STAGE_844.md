# Этап 844 — DEV-04: supervisor teardown после отзыва BAR lease

**Статус:** целевой native GSL lifecycle прошёл; DEV-04 остаётся открытым.

## Изменение

Добавлен kernel-internal `dma_домен_супервизор_завершить_по_квитанции`. После завершения компонента BAR lease может быть отозвана, но проверенная QI WAIT квитанция вместе с generation-bearing domain handle и исходным owner всё ещё позволяет supervisor безопасно снять context и освободить домен. Публичного CPL3/syscall пути у helper нет: он предназначен только для внутренней очистки ядра.

Действие принимает только домен в status 4. До receipt оно ничего не меняет; чужой owner, устаревшее поколение и повторная очистка отвергаются. Сначала сверяется и снимается ожидаемая PCI context-запись, затем освобождается слот домена. Если context уже снят, очистка может продолжиться с освобождения.

## Проверка

`python -X utf8 -m unittest tests.kernel.test_platform.PlatformTests.test_dma_domain_lifecycle` — **PASS**, 1/1 за 19.023 с. Тест создал второе поколение requester 00:05.0, снял его mapping и получил QI receipt, затем отозвал lease. Supervisor завершил detach/release; до receipt, при другом owner и stale generation реестр оставался неизменным. Domain requester 00:04.0 сохранил активность.

GUI, Dev Shell и QEMU не запускались: это внутреннее изменение ядра. Проверка native GSL/fake-MMIO; она не подтверждает runtime dispatcher, production DMA path, физическое устройство или полную K8-регрессию.

## Границы

Helper пока не вызывается из component reaper/runtime dispatcher. Следующий необходимый шаг — связать реальные kernel-owned DMA mappings и QI coordinator с owner cleanup, включая возврат PMM кадров только после receipt. DEV-04 остаётся частичным и открытым.

Предэтапный Office snapshot: `9967dd4e92dc3d5d9add4d75349fd5f51ed7f7e4`.

## Файлы

| Файл | Назначение | Строки; изменение относительно предэтапного snapshot |
|---|---|---:|
| `src/kernel/core/platform_dma.gsl` | kernel-internal receipt-gated teardown после отзыва lease | 2756; +22 |
| `tests/kernel/test_platform.py` | отказ до receipt/при чужой идентичности и cleanup после revoke | 2412; +24 |
| `docs/stages/KERNEL_STAGE_844.md` | отчёт этапа | 33 |
| `docs/reports/control-center/DEV-04-DMA-SUPERVISOR-REVOKED-LEASE-844.md` | история карточки DEV-04-660 | 10 |
| `CHANGELOG.md` | запись результата | обновлён |
| `docs/roadmap/KERNEL_ROADMAP.md` | текущая точка | обновлена |
| `docs/roadmap/KERNEL_CHECKLIST.md` | актуальный статус DEV-04 | обновлён |
