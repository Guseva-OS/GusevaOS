# Этап 854 — DEV-04: QI-квитанция в очистке DMA-владельца

**Статус этапа:** завершён по native, EFI build и целевому headless Intel QEMU профилю. **DEV-04 остаётся частичным.**

## Что сделано

- `p_reap` теперь перед освобождением ресурсов владельца проверяет связанные DMA-домены. Зарезервированный домен освобождается штатно; активный домен переводится в teardown-pending; карантинный или pending домен удерживается, пока не появится проверенная аппаратная QI WAIT-квитанция.
- В production cleanup добавлен путь к постоянному kernel-owned QI runtime: preflight runtime, публикация глобальной Context-cache + IOTLB invalidation и WAIT, чтение фактических IQH/IQT, completion и FSTS. Только успешная проверка квитанции позволяет закрыть домен и продолжить `p_reap`; timeout, fault и неопределённое состояние оставляют ресурсы закреплёнными.
- Повторная активация QI runtime принимает согласованную пустую очередь при любом выровненном смещении кольца, чтобы retry после завершённых транзакций не требовал сбрасывать аппаратные индексы.
- Добавлен целевой профиль `vtd-dma-reaper` (mode 46): UEFI передаёт таблицы VT-d тесту; QEMU готовит зарегистрированный контекст с переводом DMA выключенным, а затем проверяет путь очистки через настоящий QI WAIT. Ранее использованная фиктивная запись владельца была отклонена ядром, поэтому тест заменён на корректно зарегистрированный контекст.

## Проверки и результаты

- `python -X utf8 -m unittest tests.kernel.test_platform.PlatformTests.test_common_objects_and_devices` — **PASS**, 1/1 за 19.533 с. Native harness подтвердил удержание владельца без квитанции и очистку после успешного WAIT.
- `python tools/host/build.py --out TEMP/stage854-final --platform-case network-pci-lease --platform-count 3 --iommu-test vtd-dma-reaper` — **success**; EFI 1 582 592 байта, disk image 17 825 792 байта; image SHA-256 `af87b1594afed5cadb30c9bf8eee44736adf1aeb94d87c1ecf1e8503a13a94a4`.
- `python tools/host/qemu_acceptance.py --build TEMP/stage854-final --timeout 45 --iommu-profile intel --пропустить-приёмку-gup1` — **PASS**, QEMU 11.1 q35/TCG, 128 МиБ, 1 CPU. UART подтвердил `GSL bounded QI WAIT completed`, завершение global QI transaction и `DMA REAPER QI ACCEPTANCE PASS`.

## Границы результата

QEMU проверил настоящий путь публикации QI-пакета и аппаратное завершение WAIT. Тестовый DMA-контекст оставался подготовленным при `TE=0`; реальное DMA-обращение устройства, включение Bus Master, физические IOMMU/NIC, SMP, полная K8-регрессия и графическая приёмка не проверялись. Этот этап закрывает конкретный путь удержания/очистки владельца, но не завершает DEV-04.

Предэтапный Office Git snapshot: `b9abdbb60ca0023b1ad6f7aaf78c1dbd40f8c4de`.

## Файлы и артефакты

| Файл | Назначение | Строк |
|---|---|---:|
| `src/kernel/core/platform_dma.gsl` | QI receipt в reap cleanup и проверка тестового владельца | 3115 |
| `src/kernel/core/platform_runtime.gsl` | передача kernel state в DMA cleanup до reap | 5166 |
| `src/kernel/core/platform_acceptance.gsl` | целевой mode 46 и изолированный контекст QEMU | 1985 |
| `src/kernel/core/kernel.gsl` | передача VT-d таблиц в acceptance | 2558 |
| `src/boot/uefi/x86_64/uefi_entry.S` | передача адресов таблиц для mode 46 | 2004 |
| `src/kernel/arch/x86_64/platform_codegen.py` | резервирование таблиц тестового VT-d профиля | 4705 |
| `tools/host/build_impl.py` | регистрация режима `vtd-dma-reaper` | 825 |
| `tools/host/qemu_acceptance.py` | Intel QEMU профиль stage acceptance | 6283 |
| `docs/stages/KERNEL_STAGE_854.md` | отчёт этапа | 44 |
| `docs/reports/control-center/DEV-04-QI-REAPER-854.md` | запись результата для Control Center | 7 |
| `CHANGELOG.md` | история разработки | 5430 |
| `docs/roadmap/KERNEL_ROADMAP.md` | текущая точка DEV-04 | 253 |
| `docs/roadmap/KERNEL_CHECKLIST.md` | чек-лист и статус этапа | 1025 |
| `work/stage854-native-test.log` | журнал нативной проверки | 19 |
| `TEMP/stage854-final/build-report.json` | манифест сборки | 242 |
| `TEMP/stage854-final/boot.log` | UART-журнал headless QEMU | 242 |
| `work/stage854-office-backup.log` | подтверждение предэтапного snapshot | 1344 |
