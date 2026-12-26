# Этап 825 — DEV-04: GSL собирает Device-TLB + WAIT

**Результат:** PASS в Native и headless Intel q35/TCG QEMU. Карточка `DEV-04-660` остаётся в работе; этап закрывает только подготовку активного QI-пакета.

## Резерв и цель

- Предэтапный Office Git snapshot: `303b0df0ee245a85003350d727e8cc4e888fee98`, ветка `office/backup/stage-snapshots`.
- Убрать ручное построение двух связанных QI-записей из активного Device-TLB probe: GSL должно проверить домен/владельца, requester, IOVA и свободный сериализованный QI-ring до записи пары.
- Работа выполнена в каноническом каталоге `<локальная папка>`. Dev Shell и графический экран не открывались.

## Изменение

- Добавлено `dma_qi_device_tlb_wait_пакет_построить`: для активного requester GSL подготавливает Device-TLB invalidate и WAIT как единую пару. Проверяются активный домен/владелец, выравнивание и размер QI-ring, пустые согласованные IQH/IQT, границы, адрес WAIT completion и непересечение completion с ring.
- Descriptor строится зарегистрированным DMA requester; WAIT несёт переданный 32-битный token и completion address. Успешный результат кодирует следующий IQT offset + 1; `0` означает отказ до мутации ring. Запись в IQT и ожидание completion остаются отдельными действиями runtime.
- Активные профили QEMU теперь вызывают это GSL-действие вместо ручного создания descriptor/WAIT в assembly. Публикация и bounded WAIT остаются отдельными шагами, поэтому это ещё не production QI service.
- Добавлены Native-проверки неверного владельца, IOVA, несогласованных head/tail, перекрытия completion, сохранения кольца при отказе и корректного wrap пары через конец 4-КиБ кольца.
- Точечная проверка поймала ошибку расчёта следующего IQT при переходе `4080 → 16`; исправлен wrap с вычитанием размера кольца.
- Исправлена тестовая no-entry DLL-обвязка: добавлен inert stub `gsl_rt_panic_software_record`, необходимый только для линковки.

## Проверки

- `python -m unittest tests.kernel.test_platform.PlatformTests.test_dma_domain_lifecycle -v` — **PASS**. DMA lifecycle и multi-requester сценарии; отказные случаи не меняют QI-ring, корректная пара сериализуется и пересекает границу кольца.
- `python -m unittest tests.kernel.test_platform.PlatformTests.test_common_objects_and_devices -v` — **PASS**. 1/3/7/32 компонента, 1500 обменов, сохранение владения, лимиты, устройства и IRQ.
- Python `py_compile` для `platform_codegen.py`, `build_impl.py`, `qemu_acceptance.py` — **PASS**.
- Сборка mode 45 `vtd-context-gsl-device-tlb-active-ice-postpub` — **PASS**; Intel q35/TCG headless QEMU — **PASS**, GUP1 exit `7301`, IPC pending `0`, observer issues `0`. GSL-пара Device-TLB/WAIT опубликована; затем синтетический ICE корректно карантинирует домен. Реальный FSTS остался `0`, Bus Master выключен. EFI 2 191 360 байт, SHA-256 `0a9ce89429f37c3e16c293c59c91f6ae1890cb7ba560c99007f91fa535668fd7`; диск 17 825 792 байта, SHA-256 `31e5fd115ae015311f989a3d585fa6638229fe50d4cceeea9ab97cfd146129e6`.
- Регрессия mode 44 `vtd-context-gsl-device-tlb-active-timeout`: сборка и Intel q35/TCG headless QEMU — **PASS**. WAIT без публикации IQT завершается bounded timeout, активный домен карантинируется, context/mapping сохраняются, teardown пропускается; GUP1 exit `7301`, IPC pending `0`, observer issues `0`. Образ SHA-256 `ec97ea646d3819b32d9bbd310dbf94e836999b4d666ae8b9377525529b92e6ac`.

## Границы

Этап подтверждает построение пары QI-записей в GSL и её использование в гостевых профилях. Он не переносит публикацию IQT и ожидание в единый production runtime, не включает PCI Bus Master, не выполняет реальный DMA и не подтверждает физическое устройство, SMP или полную K8-регрессию. DEV-04 остаётся частичным.

## Артефакты

- Сводка Control Center: DEV-04, этап 825 (материал в рабочем архиве).
- Подробный перечень файлов, строк, размеров, SHA-256 и QEMU-логов: инвентарь (материал в рабочем архиве).
- Основные QEMU-логи: `work/stage825-device-tlb-wait-gsl/iommu-discovery-intel-boot.log` и `work/stage825-device-tlb-wait-regression44/iommu-discovery-intel-boot.log`.
