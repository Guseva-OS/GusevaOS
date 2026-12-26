# Этап 394 — SAFE-04: границы завершения потока syscall 74

**Дата:** 18 ноября 2026 года  
**Результат:** адресная CPL3/QEMU-приёмка PASS; этап передан на проверку. SAFE-04 остаётся открытым.

## Что подтверждено

- Главный поток каждого из двух worker-компонентов вызвал syscall 74 и получил `IPC_DENIED`; состояние главного потока не было завершено.
- Дочерний поток каждого worker-компонента вызвал syscall 74 и завершился ровно один раз с результатом `0`.
- Отказ главному потоку не сорвал дальнейшее исполнение: два worker-компонента продолжили совместную нагрузку, каждый выполнил 8 IPC-обменов и 6000 тиков планировщика; supervisor получил 16/16 ответов.
- QEMU и host-валидатор проверили пары «индекс потока — результат syscall» без предположения о порядке планирования между компонентами.
- После завершения сценария faults=0, возвращено 40 страниц, остаточные ссылки, полномочия, IPC-запросы и device leases отсутствуют.

## Приёмка

- Сборка: `python -X utf8 tools/host/build.py --platform-case scheduler-latency --out TEMP/stage394-syscall74-final` — PASS.
- Целевой запуск: `python -X utf8 tests/kernel/test_boot.py --build TEMP/stage394-syscall74-final --timeout 180` — PASS.
- Среда: QEMU 11.1.0, q35, TCG, 128 МиБ, 1 CPU.
- Итоговые машинные маркеры: `THREAD-END: PASS: main-denied=2; child-self-end=2; scheduler-soak=continued`; `SCHED-SOAK: PASS`.
- SHA-256 дискового образа: `a25ae0753a91e357b69e4dfddf3bc197074b048ac15b065bac78794e172e6668`.
- Машинные отчёты: `TEMP/stage394-syscall74-final/boot-report.json`, `platform-report.json`; журнал: `boot.log`.

## Артефакты и границы

- `src/drivers/platform_scheduler_latency.gsl` — гостевой профиль отказа главному потоку и самозавершения дочернего; относительно резервной точки +7/−0 строк (107 строк всего).
- `src/kernel/core/platform_runtime.gsl` — условный журнал результата syscall 74 для этого профиля; относительно предэтапного снимка: +13/−2 строки.
- `src/kernel/core/platform_acceptance.gsl` — итоговые проверки и маркер сквозной приёмки; +4/−1 строки.
- `tools/host/platform_check.py` — проверка результата независимо от порядка планирования и машинный отчёт; +17/−0 строк.
- `docs/stages/KERNEL_STAGE_394.md` — этот отчёт; новый файл.
- `CHANGELOG.md` и `docs/roadmap/KERNEL_CHECKLIST.md` — актуальная сводка этапа и ссылка на доказательство.
- Предэтапный снимок отправлен в Office Git: `fbf508b7ce308912b8a2fe8379e218cac81c6f31`.
- Проверена только адресная однопроцессорная нагрузка `scheduler-latency`. Это не полная регрессия K8, не SMP-проверка и не закрытие SAFE-04.
