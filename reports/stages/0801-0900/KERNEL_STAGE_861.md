# Этап 861 — DEV-04: отказ RO-записи в активном DMA-домене CPL3-владельца

**Статус: PASS в ограниченном Intel QEMU-профиле.** Запрещённая операция проверена в том же owner-bound VT-d-домене, где перед этим прошёл разрешённый DMA обмен. DEV-04 остаётся частичным: этот результат не подтверждает физический NIC, физический IOMMU или полную K8-регрессию.

## Что реализовано

- Добавлен профиль `vtd-dma-edu-owner-protection` (`iommu_test_mode=50`) для проверки разрешённого и запрещённого DMA в одном домене живого CPL3-владельца.
- Разрешённый пробный обмен ограничен RW IOVA `0x07001000`. Он не читает RO IOVA `0x07000000` до проверки запрета; это исключает предварительную read-трансляцию RO-страницы из сценария.
- RO-страница заранее заполнена sentinel `GUSE`. EDU пытается записать в неё `0xDEADBEEF`. QEMU VT-d фиксирует protection fault; гостевая проверка сверяет FSTS, reason 5, requester `0x20`, адрес `0x07000000`, неизменность страницы, idle EDU и выключенный PCI Bus Master.
- После fault домен переводится в quarantine. Затем TE отключается, сохранённый production путь `p_end → p_reap` выполняет QI WAIT и освобождает владельца/домен; PMM возвращает четыре DMA-страницы только после завершения teardown.
- Исправлена host acceptance: новый профиль теперь ждёт собственный completion marker и не требует маркеры старого DMA-reaper.

## Проверки и артефакты

- EFI build: `build_status=success`; EFI 1,606,144 байта; EFI SHA-256 `f5949d8dbc243fe1a4c59ea195761036bc77532f553b66073d6bed57677e26aa`; образ SHA-256 `5ecf13c6953e959cd6009b476562b9d5d1f91529cfed66e7552b30de9b684e95`.
- `python tools/host/qemu_acceptance.py --build TEMP/stage861-owner-protection-final --iommu-profile intel --timeout 30` — **PASS**, QEMU 11.1.0, q35/TCG, 128 МиБ, 1 CPU, headless.
- UART подтвердил `FSTS=2`, fault address `117440512` (`0x07000000`), fault info с present bit/reason 5/requester 32; значение RO-страницы до и после осталось `1196770117` (`GUSE`). EDU завершил попытку, Bus Master и VT-d TE были выключены до production teardown.
- Завершение подтвердило quarantine, QI WAIT, production reaper и освобождение четырёх PMM-страниц. Полная host acceptance сохранила проверки PCI lease/MMIO и закончилась `result=PASS`; `PLATFORM: faults=0`.
- Build/QEMU артефакты: `TEMP/stage861-owner-protection-final` (материал в рабочем архиве), гостевой журнал (материал в рабочем архиве), platform report (материал в рабочем архиве), VT-d trace (материал в рабочем архиве).

## Файлы этапа

| Файл | Назначение | Строк |
| --- | --- | ---: |
| `src/kernel/core/platform_acceptance.gsl` | RW-only разрешённый transfer, RO fault probe, quarantine и owner lifecycle | 2 530 |
| `src/kernel/arch/x86_64/platform_codegen.py` | Привязка профиля mode 50 к UEFI/codegen inputs | 4 705 |
| `src/boot/uefi/x86_64/uefi_entry.S` | Передача root/context/page-root таблиц для mode 50 | 2 004 |
| `tools/host/build_impl.py` | CLI и сборка профиля `vtd-dma-edu-owner-protection` | 833 |
| `tools/host/qemu_acceptance.py` | Проверка completion marker и сохранение существующих PCI регрессий | 6 311 |
| `docs/stages/KERNEL_STAGE_861.md` | Этот технический отчёт | 45 |
| `docs/reports/control-center/DEV-04-EDU-DMA-OWNER-PROTECTION-861.md` | Краткая история этапа для Центра разработки | 15 |
| `docs/roadmap/KERNEL_ROADMAP.md` | Текущая точка дорожной карты | 255 |
| `docs/roadmap/KERNEL_CHECKLIST.md` | Текущая точка и принятый этап в чек-листе | 1 032 |
| `CHANGELOG.md` | Запись о выполненном этапе | 5 470 |

Строки исходников — полная длина файлов на момент отчёта, не число добавленных строк. Сборка создаёт диагностические `screen.png/.ppm`, но графический интерфейс не просматривался и визуальная приёмка не выполнялась.

## Границы результата

- Это QEMU EDU/Intel VT-d проверка, не физическая сетевая карта и не переносимый тест на реальном IOMMU.
- Проверен один CPU; SMP и конкурентное изменение PTE не проверялись.
- Полная регрессия K8 не проводилась. DEV-04 остаётся частичным.
- Графический демостенд не запускался.

Предэтапный Office snapshot: `3a79de7d69c20e60b0cf51ff39976570b440b8f5`.
