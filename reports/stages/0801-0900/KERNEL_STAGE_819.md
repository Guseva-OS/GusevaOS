# Этап 819 — DEV-04: проверка bounded timeout VT-d QI WAIT

**Результат:** PASS для test-only Intel VT-d QEMU пути. DEV-04 и карточка `DEV-04-660` остаются в работе.

## Резерв и цель

- Предэтапный Office Git snapshot: `51f9cc35146cb6f7baf7319d81146808579b5048`, ветка `office/backup/stage-snapshots`.
- Проверить timeout-ветку нового GSL QI WAIT action в госте, а не только его успешное завершение.
- Работа выполнена в канонической папке `<локальная папка>`; Dev Shell и изображение экрана не запускались и не открывались.

## Реализация

- После нормального QI WAIT test guest вызывает тот же GSL action с корректной базой, completion pointer и token, но с допустимым ожидаемым IQT `0x40`, который намеренно не совпадает с завершённой позицией кольца `0x30`; бюджет равен одному опросу.
- Гость требует код результата `2` (timeout), иначе завершает сценарий ошибкой. Этот повторный вызов выполняет только чтения регистров/токена и не публикует дескрипторы.
- Host acceptance для обычного GSL QI и GSL Device-TLB профиля теперь требует и маркер успешного WAIT, и маркер ограниченного timeout.

## Проверки

- `python -m py_compile src/kernel/arch/x86_64/platform_codegen.py tools/host/qemu_acceptance.py` — **PASS**.
- `python -m unittest tests.compiler.test_ports -v` — **6/6 PASS**.
- Свежая сборка `python tools/host/build.py --out work/stage819-gsl-qiwait-timeout --iommu-test vtd-context-gsl-device-tlb-active-map` — **PASS**. EFI: 2 187 776 байт, SHA-256 `bb1ceed85a606cd9aa29778b7bd1ada562735a016dbfa2a08ebda6e61f06e0b5`; образ SHA-256 `42459c3eb2b9416357674bbf08551e42bd67d9c0ced6bcc82e4d25c38305fe7b`.
- Headless Intel VT-d QEMU acceptance — **PASS**, QEMU 11.1.0, q35/TCG, 128 MiB. GUP1 exit `7301`, outstanding IPC `0`, observer issues `0`. UART подтвердил оба результата GSL WAIT: complete и timeout. Acceptance завершился успешно, что также подтвердило продолжение гостевого сценария после намеренного timeout.
- Артефакты сборки и диагностики (материал в рабочем архиве). Автоматически созданный кадр не просматривался.

## Ограничения

Проверены успешное ожидание и ограниченный timeout на одном test-only UP QEMU профиле. Аппаратная fault/status ветка нового WAIT отдельно не инъецировалась. Production QI service, физическая DMA/NIC, SMP и полная K8-регрессия не подтверждены; DEV-04 остаётся открытым.

## Файлы этапа

Изменения кода посчитаны относительно snapshot `51f9cc35146cb6f7baf7319d81146808579b5048`.

| Файл | Строк сейчас | Изменение | Назначение |
|---|---:|---:|---|
| `src/kernel/arch/x86_64/platform_codegen.py` | 4418 | +9/−0 | Guest timeout invocation с несовпадающим IQT и проверкой кода 2 |
| `tools/host/qemu_acceptance.py` | 6168 | +3/−1 | Acceptance требует timeout marker |
| `docs/stages/KERNEL_STAGE_819.md` | 42 | новый | Отчёт этапа |
| `docs/reports/control-center/DEV-04-QI-WAIT-TIMEOUT-819.md` | 9 | новый | Сводка карточки Control Center |
| `docs/roadmap/KERNEL_CHECKLIST.md` | 991 | +3/−1 | Текущая точка и отметка подэтапа |
| `docs/roadmap/KERNEL_ROADMAP.md` | 236 | +2/−1 | Результат и открытые границы |
| `CHANGELOG.md` | 5212 | +7/−0 | История этапа |
| `work/stage819-gsl-qiwait-timeout/stage819-artifact-inventory.md` | 108 | новый | 100 файлов: размеры, строки и SHA-256 |
