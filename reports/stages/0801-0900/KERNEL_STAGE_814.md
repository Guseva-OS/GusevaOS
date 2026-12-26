# Этап 814 — DEV-04: GSL публикует VT-d IQT через typed MMIO

**Результат:** PASS для базовой и timeout-приёмки GSL IQT публикации в специальном Intel VT-d QEMU профиле. DEV-04 остаётся в работе: production QI service не реализован.

## Задача и резерв

- Активная карточка Control Center: `DEV-04-660`.
- Предэтапный Office Git snapshot: `e01984436a05e73df70cc9da128753d1c4bc49a8`.
- Цель: заменить один test-only прямой assembly IQT store общим GSL action, сохранив проверку адреса, сериализацию MMIO и readback до ожидания completion.

## Реализация

- Добавлено `dma_qi_iqt_опубликовать`: принимает VT-d register base и QI tail; требует ненулевую 4-KiB-aligned base ниже 4 GiB, tail ниже 4096 и 16-byte aligned.
- Action пишет только фиксированный `base + 0x88` (IQT), читает тот же регистр обратно и возвращает успех только при совпадении.
- `mmio_write32` теперь выполняет `mfence` перед volatile `movl` и сохраняет compiler `memory` clobber.
- Для IOMMU test modes 40–44 test harness вызывает action вместо собственной assembly записи IQT. Прочие register programming/status loops остаются assembly; это не production service.

## Проверки

- `python -m unittest tests.compiler.test_ports -v` — **6/6 PASS**.
- Active-map: свежая сборка PASS; EFI SHA-256 `8000a561a2e9da1bfb87ed9b261bd73331e7314824f35512c1f090071166b253`, image SHA-256 `74d2a066b2772bf654c1260b4d967573e3caafdb7a654ebee86fbe38e560e926`.
- Timeout: свежая сборка PASS; EFI SHA-256 `026ce6f6dbfe5561295edff20cf550564435c0ea7d56139cf854393d5e343e34`, image SHA-256 `8d92989dbcfbe7a0ecf98b03ce73950af81616ce029e8ee18f2fe31a1212f26f`.
- Оба запуска: QEMU 11.1, q35/TCG, 128 MiB, Intel VT-d profile; headless acceptance **PASS**. UART в обоих случаях подтвердил `GSL published IQT through typed MMIO and verified readback`.
- Active-map подтвердил Device-TLB descriptor + WAIT completion, QIES disabled при TE=0. Timeout profile подтвердил bounded timeout, quarantine, сохранение context/mapping и отказ teardown.
- Оба acceptance отчёта: GUP1 CPL3 exit `7301`, outstanding IPC `0`, observer issues `0`.
- Визуальный экран не открывался. Утилита создала screenshot артефакты, но они не просматривались; проверка была по UART/QEMU отчетам.

## Границы

Изменённый host assembly всё ещё запускает ограниченный тестовый сценарий; он вызывает GSL только для публикации IQT. Настройка IQA, включение QI, чтение IQH/FSTS и bounded polling пока остаются в тестовом assembly. Это не kernel production QI service, не полноценный GSL VT-d driver, не аппаратная DMA/NIC, не физическая приёмка и не K8-регрессия. `dma_qi_iqt_опубликовать` предполагает, что доверенный caller передал уже найденную и отображённую UEFI register page; action проверяет её форму/range, но сама не доказывает mapping/ownership.

## Изменённые файлы

Строки — текущее количество; изменения подсчитаны относительно предэтапного Office snapshot.

| Файл | Строк сейчас | Изменение | Назначение |
|---|---:|---:|---|
| `src/kernel/core/platform_dma.gsl` | 1992 | +16/−0 | GSL action для фиксированного IQT register и readback |
| `src/kernel/arch/x86_64/platform_codegen.py` | 4378 | +8/−2 | QEMU test path вызывает GSL IQT publisher |
| `src/compiler/bootstrap-python/gslc.py` | 944 | +2/−2 | Fence перед MMIO write32/write64 |
| `tests/compiler/test_ports.py` | 66 | +2/−2 | Ожидание CPU fence в generated code |
| `docs/stages/KERNEL_STAGE_814.md` | 49 | новый | Полный отчёт этапа |
| `docs/reports/control-center/DEV-04-QI-IQT-GSL-MMIO-814.md` | 12 | новый | Сводка активной карточки |
| `docs/roadmap/KERNEL_CHECKLIST.md` | 983 | +3/−1 | Сводка и история этапа |
| `docs/roadmap/KERNEL_ROADMAP.md` | 231 | +2/−1 | Текущая точка |
| `CHANGELOG.md` | 5178 | +8/−0 | Запись этапа |
| `work/stage814-gsl-iqt/stage814-artifact-inventory.md` | 212 | новый | 206 local build/QEMU artifacts: byte size, text line counts and SHA-256 |

Ключевые логи и два headless acceptance JSON сохранены в `work/stage814-gsl-iqt/`; полный перечень — в inventory. Карточка DEV-04-660 остаётся `progress`.
