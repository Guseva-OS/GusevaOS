# Этап 772 — DEV-04: PMM PT pool в cross-PDE IOVA lifecycle

**Дата:** 28 ноября 2026 года  
**Статус:** критерий Stage 772 принят Codex после самопроверки по focused Native и Intel q35/TCG QEMU; DEV-04 остаётся частичным.

## Цель и результат

Проверить, что PMM-backed пул leaf page tables работает вместе с существующим first-fit IOVA mapping и безопасным teardown через границу соседних PDE.

Гостевой сценарий выделяет PT pool и две отдельные data-страницы, пока DMA-домен зарезервирован ищет двухстраничное окно с IOVA `0x081ff000`, проверяет записи обеих соседних PT и отклоняет duplicate map без изменения PTE. Затем домен активируется, переводится в quarantine, cross-PT диапазон снимается атомарным действием, контекст отсоединяется, PT и data возвращаются в PMM. Свободные и занятые счётчики PMM после очистки совпадают с начальными.

Порядок важен: map API принимает только зарезервированный домен. Поэтому сначала строится отображение и проверяются отказы, затем выполняется activation; освобождение допускается после quarantine/unmap и detach. Отдельный Native сценарий также портит вторую PTE и подтверждает, что отказ полного preflight не очищает только первую половину диапазона.

## Проверки

- `python -m unittest tests.kernel.test_platform.PlatformTests.test_pmm_dma_mapping_quarantine_unmap_and_return` — PASS 1/1; тест проверяет first-fit через PDE, занятый блокирующий диапазон, duplicate refusal, атомарный отказ на повреждённой второй PTE, quarantine-unmap, detach и zeroed PMM reuse.
- Свежая сборка:
  `python tools/host/build.py --platform-case рабочий-стол --iommu-test vtd-dma-gsl-pmm-teardown --out TEMP/stage772-vtd-dma-gsl-pmm-teardown` — PASS.
- Свежая приёмка:
  `python tools/host/qemu_acceptance.py --build TEMP/stage772-vtd-dma-gsl-pmm-teardown --iommu-profile intel --timeout 120` — PASS. Машинный отчёт `interactive-report.json` содержит ожидаемый маркер `DMA PT POOL TEST PASS`, `result=PASS`, `mouse_event_delivered=true`; QEMU version not recorded (old qemu=16 was VT-d VER=0x10), q35, TCG, 128 МиБ, один CPU.

| Артефакт | Размер | SHA-256 |
|---|---:|---|
| `BOOTX64.EFI` | 2 161 664 байта | `597ac50f62d1a5af6dd52fdd40d13c482541ac3d15cf783878299eeaf60fd279` |
| `guseva-p0.img` | 17 825 792 байта | `1c15e8208b0a64131aa14f4bcd04fcd0c8c035a88ce603a492b69e8a2b095fe0` |

## Границы результата

Requester `00:05.0` — синтетический и отсутствует; профиль проверяет структуру и lifecycle в госте, а не передачу устройством данных. Bus Master и VT-d translation для него не включались. Физическая NIC, реальная DMA, NIC RX/TX, прямой ITE/timeout, произвольный multi-requester recovery, SMP и полная K8-регрессия этим этапом не подтверждены. DEV-04 остаётся открытым.

Интерактивный `TEMP/demo-active` не пересобирался и не заменялся: этот QEMU acceptance использовал отдельный каталог `TEMP/stage772-vtd-dma-gsl-pmm-teardown`.

## Снимок и подробный отчёт

Предэтапный Office Git snapshot: `4f676f2552f7318be2761f46a174b6ee7ebff1f7` (`backup/stage-snapshots`), метка `772 — DMA PT pool mapping lifecycle`. Подробные изменения файлов и артефактов перечислены в отчёте Control Center (материал в рабочем архиве) и инвентаре сборки (материал в рабочем архиве).
