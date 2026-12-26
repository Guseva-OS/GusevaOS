# Этап 997 — контрольная регрессия current tree и исправление IPC cancel

**Результат: PASS для локальной UP/QEMU регрессии.** SAFE-09 остаётся открытым; DEV-04 остаётся частичным до аппаратной приёмки.

## Что обнаружено и исправлено

Общая нативная регрессия выявила один дефект в syscall 53. При статусе запроса `queued` ветка отмены выставляла успех и очищала запрос, но независимый следующий `otherwise` перезаписывал результат `IPC_BAD_MESSAGE`. В `src/kernel/core/platform_core.gsl` состояния отмены теперь образуют взаимно исключающую ветвь. Тест оставлен с диагностикой полей запроса для будущей локализации подобных отказов.

## Приёмка

- Compiler: `python -X utf8 -m unittest discover -s tests/compiler -v` — **41/41 PASS**.
- Kernel: `python -X utf8 -m unittest discover -s tests/kernel -v` — **166/166 PASS**; differential SAFE-05 fuzz-прогоны также завершились PASS.
- Integration: `python -X utf8 -m unittest discover -s tests/integration -p "test_*.py" -v` — **26/26 PASS**.
- Целевой `test_ipc_cancel_request` после исправления — PASS: чужой владелец отклонён, владелец отменяет queued-запрос, повтор отмены идемпотентен, получатель получает `IPC_CANCELLED`, после чтения ticket становится stale, ссылки и квоты очищены.
- Свежая сборка `network-pci-lease` / `vtd-dma-e1000-rx-multi`; QEMU 11.1.0, q35/TCG, 128 MiB, 1 CPU — **PASS**, `KERNEL: halt`, три CPL3-компонента. E1000e TX: 2 дескриптора завершены и 2 кадра независимо найдены в capture; RX: 3 кадра приняты через три дескриптора.
- Образ SHA-256: `b757dfd7fd0dbb440fcc9da69f874d794acc6fbf00bb85150d57203a33a459d1`.

## Границы

Это однопроцессорная тестовая кампания QEMU, а не физическая NIC/IOMMU-приёмка, SMP-регрессия или доказательство завершения DEV-04. Она не проверяет FS-01 recovery/revalidation и не закрывает SAFE-09. Для SAFE-09 остаётся сквозная supervisor-controlled recovery/revalidation интеграция с независимым живым CPL3-соседом; текущий FS-01 QEMU-профиль запускает файловую службу напрямую.

## Артефакты и изменения

- Источники и тест: `src/kernel/core/platform_core.gsl`, `tests/kernel/test_platform.py`.
- Отчёты: `docs/stages/KERNEL_STAGE_997.md`, `docs/reports/control-center/DEV-04-K8-REGRESSION-997.md`.
- Журналы: `TEMP/stage997-dev04-current-k8/compiler-rerun.log`, `kernel-rerun.log`, `integration-tests.log`, `build-rerun.log`, `qemu-intel-rerun.log`; соответствующий свежий образ и отчёт находятся в `TEMP/stage997-dev04-current-k8/dma-build-rerun/`.
- Предэтапный Office Git snapshot: `f39f6b7e25aa2f95720079cf775b70d906ee57ba`. Снимок создан до изменения кода; его метка отражала первоначально запланированную подзадачу SAFE-09, затем порядок работ был переключён на требуемую контрольную K8-проверку после обнаруженного регрессионного отказа.
