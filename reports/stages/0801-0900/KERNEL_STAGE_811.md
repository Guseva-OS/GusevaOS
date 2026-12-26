# Этап 811 — DEV-04: активация DMA-домена только по проверенному снимку QI

**Результат:** целевой контракт активации реализован и прошёл focused native и headless QEMU проверки. DEV-04 остаётся частичным; карточка `DEV-04-660` остаётся в работе.

## Резерв

- Предэтапный Office snapshot: `3c7ce07b3816357e7c91e14a73ff00e1c5fa3a25`, ветка `office/backup/stage-snapshots`.

## Изменение

- Добавлен `dma_qi_снимок_завершён`: он ограничивает и выравнивает IQH/IQT и ожидаемые offsets, проверяет 32-битные completion/FSTS, требует ненулевой ожидаемый token, чистые IQE/ITE, совпадение фактических и ожидаемых IQH/IQT/token и отсутствие timeout.
- `dma_домен_активировать` больше не принимает caller-controlled boolean. Активация разрешается только после проверенного снимка WAIT и прежних owner/generation/context/table checks.
- Kernel self-check и native ABI обновлены. В self-check используются явно помеченные синтетические снимки; они не считаются аппаратным readback.
- QEMU codegen для mode 33, 40–44 передаёт снимок соответствующей VT-d очереди и completion state. Повторная активация после отказа получает значения из VT-d.
- Stage 810 harness исправлен: у ctypes detach-вызовов удалены лишние аргументы. Python ctypes молча игнорировал аргументы сверх объявленного `argtypes`; core detach поведение от этого не менялось.
- Mode 41 QEMU acceptance исправлен под действующий GSL-контракт карантина: домен в quarantine не активируется повторно; teardown descriptor разрешено построить для безопасного teardown, но IQT не меняется и команда не публикуется. Host проверяет descriptor, неизменные head/tail/token, активные TE/QIES, чистый реальный FSTS.ITE и выключенный Bus Master.

## Проверки

- `python -m unittest tests.kernel.test_platform.PlatformTests.test_dma_domain_lifecycle -v` — PASS, 1 focused test.
- `python -m py_compile src/kernel/arch/x86_64/platform_codegen.py tests/kernel/test_platform.py tools/host/qemu_acceptance.py` — PASS.
- Headless Intel q35/TCG QEMU с явным `--пропустить-приёмку-gup1`: mode 33 PASS (QI receipt и DMA teardown); mode 40 PASS (активация по завершённому снимку); mode 41 PASS (синтетический ITE, quarantine, неопубликованный teardown descriptor); mode 42 PASS (ITE после публикации); mode 43 PASS (IQE после публикации); mode 44 PASS (bounded timeout/quarantine).
- Свежие целевые сборки для профилей 33, 40, 42–44 PASS; mode 41 финальная headless сборка/QEMU PASS. Последний образ mode 41 SHA-256 `1881d1eb3f691b89196df115ee6f94819613ef5dcc751093e90208d98be9a90d`.
- В Stage 811 запуск без `--пропустить-приёмку-gup1` выполнялся на IOMMU-специализированном образе `vtd-context-gsl-device-tlb-active-map` (SHA-256 `034929d7c78e1708e9a33a254d7c4d9fa0fdfc34bf5fc69f84e37c7e2173e4ad`) и вернул `799980` (`IPC_TIMEOUT`). Это не было подтверждением отказа обычного GUP1-пути. Stage 812 проверил стандартный desktop build без IOMMU test mode три раза на одном и том же образе; все три прогона завершились PASS, exit code 7301, outstanding IPC 0. Совместный прогон GUP1 на IOMMU fault-профиле остаётся вне приёмки.

## Границы

Тест-only Intel EDU/VT-d путь в однопроцессорном QEMU; это не production QI runtime и не физическая DMA/NIC. Mode 41 использует синтетический ITE override, а реальный FSTS.ITE проверяется на отсутствие установленного бита. Полная K8-регрессия не выполнена. Графический экран и кадры не просматривались.

## Изменённые и созданные файлы

Точный перечень файлов и сгенерированных артефактов этапа, размеры, строки и SHA-256 — в inventory (материал в рабочем архиве), 1 296 файлов. Основные исходные файлы (строк на момент отчёта): `src/kernel/core/platform_dma.gsl` — 1 976; `src/kernel/core/kernel.gsl` — 2 558; `src/kernel/arch/x86_64/platform_codegen.py` — 4 372; `tests/kernel/test_platform.py` — 2 105; `tools/host/qemu_acceptance.py` — 6 162. Отчёт этапа — 32 строки; Control Center report — 17; checklist — 978; roadmap — 229; CHANGELOG — 5 156. В реестре Центра разработки добавлена запись прогресса карточки `DEV-04-660` и экспортирован offline view.
