# Этап 685 — DEV-04: публикация context entry из GSL DMA-домена

**Статус: PASS для целевого QEMU-профиля. DEV-04 остаётся частично реализованным.**

## Цель

Связать зарегистрированный в ядре DMA-домен с Intel VT-d root/context entries и проверить опубликованные байты на QEMU. Запрашивающее устройство — QEMU EDU по BDF `00:04.0`; Translation Enable и PCI Bus Master должны оставаться выключенными.

## Реализация

- Добавлен test-only профиль `vtd-context-gsl` и третий выровненный page-root буфер в UEFI ABI.
- На входе ядра GSL инициализирует root/context таблицы, регистрирует BDF `00:04.0` в реестре DMA-доменов и вызывает общий `dma_домен_контекст_построить`.
- Проверка не активирует домен: параметр завершения аппаратной инвалидации не подменяется, `dma_домен_активировать` не вызывается.
- Только после построения записей тестовый Intel VT-d путь публикует RTADDR и выполняет SRTP; TE остаётся выключенным.
- QEMU acceptance снимает root, context и page-root страницы через QMP и проверяет адреса, непересечение, точные записи для BDF/DID/AW и отсутствие остальных записей.
- В QEMU подключён EDU на `00:04.0`. Ядро подтвердило выключенный Bus Master для всех шести PCI-функций, без ошибок readback.

## Проверки

- Предэтапный Office Git snapshot: `d87d95c770f9e5468baa20b9cc8ce16d325df9fd` (`685 — публикация VT-d context entry из DMA-домена`).
- `python tests/kernel/test_platform.py PlatformTests.test_dma_domain_lifecycle` — PASS.
- `python tools/host/build.py --iommu-test vtd-context-gsl --out TEMP/stage685-vtd-context-gsl-desktop` — PASS.
- `python tools/host/qemu_acceptance.py --build TEMP/stage685-vtd-context-gsl-desktop --iommu-profile intel --timeout 60` — PASS; QEMU version not recorded (old qemu=16 was VT-d VER=0x10), q35/TCG, 128 МиБ, 1 CPU.
- Полный интерактивный desktop acceptance: экран 1280×800, мышь READY, событие ввода доставлено, порядок загрузки пакетов завершён.
- QMP: RTADDR/root=`0x0000000005c43000`, context=`0x0000000005c44000`, page-root=`0x0000000005c45000`; RTPS=1.
- Root entry для шины 0: `(0x0000000005c44001, 0)`.
- Context entry BDF `00:04.0`, DID=1, AW=1: `(0x0000000005c45001, 0x101)`.
- Остальные root/context записи и все 512 записей page-root нулевые. QEMU PCI readback: 6/6 Bus Master выключены, ошибок 0. `TE=0`, DMA remapping не включён.
- EFI: 1 976 320 байт, SHA-256 `d5f62a0c686ab37b8f11068ec877990fa67c348f48bc2909fd3a4b17f677b9c3`. Дисковый образ: 17 825 792 байта, SHA-256 `d45996c2ba8972c7350765d0bbf8bf0d47d21f49e329b5dde8fa6baf70478d30`.

## Границы результата

Этап доказывает формирование и публикацию одной context entry из зарегистрированного BDF, а не готовую DMA-изоляцию. Page-root намеренно пуст; TE и Bus Master выключены; домен остаётся зарезервированным, а не активным. Реальное завершение IOTLB/context-cache invalidation перед активацией, безопасное построение IOVA/буферов, обработка нескольких активных устройств и физическая проверка остаются открытыми.

## Файлы и артефакты

Изменены пять файлов реализации: `src/boot/uefi/x86_64/uefi_entry.S`, `src/kernel/core/kernel.gsl`, `src/kernel/arch/x86_64/platform_codegen.py`, `tools/host/build_impl.py`, `tools/host/qemu_acceptance.py`. Их размеры и число строк, а также состав проверочной сборки перечислены в инвентаре этапа (материал в рабочем архиве). Полный лог QEMU находится в `TEMP/stage685-vtd-context-gsl-desktop/iommu-discovery-intel-boot.log`; машинное подтверждение — в `iommu-discovery-intel-report.json` и трёх `vtd-*.bin` снимках.
