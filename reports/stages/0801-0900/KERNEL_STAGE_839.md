# Этап 839 — DEV-04: поиск DMA-домена по device identity

**Статус:** kernel primitive и целевой native-сценарий прошли; DEV-04 остаётся открытым.

## Что добавлено

- `dma_домен_активный_для_устройства` возвращает полный generation-bearing handle только для активного домена, совпадающего одновременно по владельцу и полному PCI BDF. Quarantine, иной owner, функция устройства и неоднозначное совпадение не разрешают новый DMA запрос.
- `dma_домен_состояние_проверить` теперь проверяет ненулевой выровненный адрес и переполнение диапазона до чтения заголовка. Null registry ранее приводил native harness к access violation; теперь lookup отказывает до dereference.

## Проверка

`python -X utf8 -m unittest tests.kernel.test_platform.PlatformTests.test_dma_domain_lifecycle` — **PASS**, 1/1 за 19.251 с. Native harness подтвердил точный поиск BDF 00:04.0 и 00:05.0 с разными владельцами, отказ неправильного owner/function, отказ после quarantine, а также null/truncated registry без access violation. Kernel helper компилируется в ходе целевого platform harness.

Ядро, QEMU, Dev Shell и GUI не запускались. Это native GSL helper и fake-MMIO suite, не production DMA mapping или физическое DMA.

## Границы и продолжение

Примитив пока не вызывается syscall dispatcher. CPL3 DMA map/unmap, persistent VT-d/QI runtime, PCI BAR-to-lease binding, guest acceptance для runtime и физический NIC/DMA открыты. DEV-04 не закрыт. Следующий шаг — использовать owner+BDF resolver в generation-bound буферном mapping lifecycle, не выдавая приложению raw physical address или произвольный requester ID.

## Файлы

| Файл | Назначение | Строки сейчас; изменение от snapshot |
|---|---|---:|
| `src/kernel/core/platform_dma.gsl` | активный DMA-domain resolver и безопасная проверка state range | 2533; +33 |
| `tests/kernel/test_platform.py` | owner/BDF/quarantine/null-range проверки | 2288; +9 / −0 |
| `docs/stages/KERNEL_STAGE_839.md` | этот отчёт | 32 |
| `docs/reports/control-center/DEV-04-DMA-OWNER-BDF-839.md` | история DEV-04-660 | 10 |
| `CHANGELOG.md` | запись результата этапа | обновлён |
| `docs/roadmap/KERNEL_ROADMAP.md` | текущая точка | обновлена |
| `docs/roadmap/KERNEL_CHECKLIST.md` | открытая граница DEV-04 | обновлён |

Предэтапный Office snapshot: `6507a82d5df1c3151e880ae812aaf68ba40ba151`.
