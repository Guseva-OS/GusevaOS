# Этап 872 — DEV-04: отказ recovery при несовпадении владельца

**Дата:** 30 ноября 2026 года  
**Результат:** PASS в native targeted и Intel q35/TCG QEMU; DEV-04-660 остаётся в работе.  
**Предэтапный Office snapshot:** `8ab9d4b24db7a50a6f039357a17b75e146d12802` (`office/backup/stage-snapshots`).

## Изменение

Перед восстановлением IQE ядро теперь проверяет заголовок DMA registry, диапазон слота, поколение, владельца, BDF и допустимое состояние домена. Эта проверка идёт до построения пары дескрипторов, изменения QI-кольца и установки runtime latch. Latch состояния QI устанавливается после полного owner/ring readback, непосредственно перед изменением completion и очисткой IQE.

В существующий гостевой тест IQE добавлена первая попытка recovery с чужим owner. Она обязана завершиться отказом, сохранив runtime state 4, IQE, IQH/IQT, оба исходных QI-дескриптора и completion. Затем тот же запрос повторяется с действительным владельцем; успешный путь должен пройти recovery и штатный WAIT.

## Проверки

- `python -m unittest tests.kernel.test_platform.PlatformTests.test_dma_domain_lifecycle -v` — PASS, 1/1. Тест также подтвердил отказ malformed/foreign-owner QI input без изменения registry, QI-кольца и MMIO.
- EFI-сборка для `network-pci-lease` и `vtd-dma-edu-owner-pin-finalize-qi-iqe` — `build_status=success`; EFI 1 692 160 байт, SHA-256 `311e9342105ab36a34aa4ae6d94cdd1f0330c3b69a6964c888e18ab175f28615`; образ 17 825 792 байта, SHA-256 `9c94a1e24fc8ce8294aafbb852a075d76fdfe9af9cf3f67ad748ccfb42fb5791`.
- `python -X utf8 tools/host/qemu_acceptance.py --build TEMP/stage872-qi-owner-refusal --iommu-profile intel --timeout 120` — PASS, Intel q35/TCG, один CPU.
- Гостевой журнал подтверждает `owner preflight valid=0`, `foreign-owner recovery refused=1` и `foreign-owner refusal preserved runtime/IQE/ring/completion=1`. Следующая попытка с настоящим owner даёт `owner preflight valid=1`, успешный retry WAIT, `FSTS=0`; затем освобождены pin, DMA-domain и owner.
- Host report: `PASS_QEMU_IQE_RECOVERED`, в том числе `foreign_owner_recovery_refused=true` и `foreign_owner_refusal_preserved_runtime_iqe_ring_completion=true`.

## Границы

Проверен известный mismatch владельца в одном сериализованном UP QEMU сценарии с эмулируемым Intel VT-d. Это не полная матрица повреждений заголовка/слота/IOVA, не физическое устройство, не SMP и не полная K8-регрессия. DEV-04-660 не закрывается; следующий шаг — сверка обязательной постизменённой K8-регрессии и остальных открытых критериев DEV-04.

## Файлы и строки

| Файл | Назначение | Строки |
|---|---|---:|
| `docs/stages/KERNEL_STAGE_872.md` | Этот отчёт | 39 |
| `docs/reports/control-center/DEV-04-QI-IQE-OWNER-REFUSAL-872.md` | Запись карточки | 24 |
| `src/kernel/core/platform_dma.gsl` | Preflight и порядок latch | 4 426 всего |
| `src/kernel/core/platform_runtime.gsl` | Recovery call path | 6 162 всего |
| `tools/host/qemu_acceptance.py` | Проверка guest markers и JSON evidence | 6 663 всего |
| `tests/kernel/test_platform.py` | Целевой native lifecycle suite | 3 311 всего |
| `TEMP/stage872-qi-owner-refusal/platform-report.json` | Отчёт QEMU acceptance | 5 432 байта |
| `TEMP/stage872-qi-owner-refusal/iommu-discovery-intel-boot.log` | Гостевой UART-журнал | 389 строк, SHA-256 `bf5d163fd613d872413e3c54b369a8d2011168d893b230b1450ed9439262b16d` |
| `CHANGELOG.md` | История разработки | обновлено |
| `docs/roadmap/KERNEL_CHECKLIST.md` | Чек-лист | обновлено |
| `docs/roadmap/KERNEL_ROADMAP.md` | Текущая точка | обновлено |
