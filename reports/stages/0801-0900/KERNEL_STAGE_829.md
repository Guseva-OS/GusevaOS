# Этап 829 — DEV-04: запрет alias QI-буферов с VT-d MMIO

**Результат:** PASS в Native и Intel q35/TCG headless QEMU. `DEV-04-660` остаётся в работе.

## Резерв и риск

- Предэтапный Office Git snapshot: `d157eb46eca569d58b7d762015bdf0c37f533067`.
- Active Device-TLB action принимал VT-d MMIO base, QI ring и completion отдельно, но не проверял, что последние два адреса попадают в ту же страницу, что и регистры контроллера. Запись дескрипторов или сброс completion могли адресовать регистры MMIO.

## Изменение

- `dma_qi_device_tlb_wait_выполнить` теперь до чтения регистров проверяет 4-КиБ диапазон VT-d MMIO и отклоняет пересечение с QI-кольцом либо 8-байтовым completion. Также проверяется, что диапазон MMIO не переполняется и остаётся в текущем below-4-GiB контракте.
- Native lifecycle harness выделяет три смежные low-memory страницы и проверяет активный домен в двух случаях: QI ring совпадает с MMIO base; completion расположен внутри MMIO-страницы. Оба вызова должны вернуть preflight отказ до записи/чтения транзакции, сохранив домен и всю MMIO-страницу.

## Проверки

- `python -m unittest tests.kernel.test_platform.PlatformTests.test_dma_domain_lifecycle -v` — **PASS**; включая stage 827 (13 preflight refusal cases), stage 828 (registry alias/wrap) и две новые MMIO alias-пробы.
- Свежая сборка `--iommu-test vtd-context-gsl-device-tlb-active-map` — **PASS**.
- Intel q35/TCG headless QEMU active-map acceptance — **PASS**, 128 МиБ, 1 CPU; log: `GSL active Device-TLB + WAIT transaction completed`, `QIES=1 TE=1`, ITE/IQE clear; report `result=PASS`, GUP1 exit `7301`, IPC pending `0`, observer issues `[]`.
- EFI image: 2 192 384 bytes, SHA-256 `a87fa01fc8c572c6c9885237ecf0098890f6c0b22be435bd91e13d438f1f8417`. Disk image: 17 825 792 bytes, SHA-256 `ff0c3d2e4d509b7a52fccd4c483dac83196053c04d794e3c0d7ce61a548ff5ca`.

## Границы

Это сериализованный UP test/bootstrap путь и Native MMIO alias guard. Этап не подтверждает production QI service, аппаратную DMA/NIC, SMP или полную K8-регрессию. Dev Shell/GUI не запускались; DEV-04 не закрывается.

Полный инвентарь файлов и доказательств: инвентарь этапа (материал в рабочем архиве).
