# Этап 464 — SAFE-04: отказ PMM при создании leaf page table syscall 35

**Решение Codex: принять узкую CPL3/QEMU-проверку. SAFE-04 остаётся открытым.** Предэтапный резерв Office Git: `d5d3aa142a51b42471a6a3dbf4a03a1557f1eccd` (`backup/stage-snapshots`).

## Что проверено

- Два CPL3-компонента (65538 и 65539) предварительно отобразили и освободили VA `34361835520` (page index 512, PDE index 1), чтобы создать map/bitmap/reverse-метаданные и оставить PDE/PTE отсутствующими.
- При следующем syscall 35 с тем же VA PMM однократно отказал именно на выделении кадра новой leaf page table. Оба вызова вернули `IPC_EMPTY`; PDE/PTE не появились, метаданные не изменились, page usage и число свободных кадров сохранились, счётчик отказов выделения увеличился на один, остаток injection hook равен нулю.
- Повторное отображение создало две ожидаемые страницы (leaf table и data), CPL3 проверил zero-fill и сигнатуру `464464`, syscall 36 освободил обе страницы. Финальный page usage совпал с baseline каждого компонента.
- Host-checker сверил семь вызовов на владельца, адрес, результаты, usage и сигнатуру; машинный platform report содержит отдельные поля `syscall35_leaf_page_table_pmm_failure` и `syscall35_leaf_page_table_pmm_fault_injections`.

## Проверка

- Свежая сборка профиля `scheduler-latency` — PASS.
- QEMU-приёмка — PASS; QEMU QEMU emulator version 11.1.0 (v11.1.0-12130-ge470268ff4), q35/TCG, 128 МиБ, 1 CPU; `KERNEL: halt`.
- Общий профиль: 3 компонента, 16/16 IPC-ответов, возвращено 635 страниц; `faults=0`, остаточные registry references=0, device leases=0.
- Image SHA-256: `45442a46b44405192743ac94cf33563516ccad07fe43ba7149913a6288b67da1`; EFI SHA-256: `19061c9f6ad2b311041d1df17f638423e76eaa18b9fd668c524b925e8dbc993c`.
- ABI не менялся.

Команды:

```powershell
python -X utf8 tools/host/build.py --platform-case scheduler-latency --out TEMP/stage464-safe04-page-table-pmm-fail
python -X utf8 tools/host/qemu_acceptance.py --build TEMP/stage464-safe04-page-table-pmm-fail --timeout 240
```

Машинные доказательства: build report (материал в рабочем архиве), boot report (материал в рабочем архиве), platform report (материал в рабочем архиве), UART (материал в рабочем архиве).

## Границы

Принят только адресный syscall 35 сценарий на одном CPU в QEMU. Это не закрывает SAFE-04 целиком и не подтверждает SMP, полную K8-регрессию или физическое оборудование.

## Файлы этапа

| Файл | Назначение | Изменения относительно предэтапного Office Git snapshot |
|---|---|---:|
| `src/kernel/core/platform_runtime.gsl` | Инъекция отказа кадра leaf page table, проверка PDE/PTE, квот и PMM | +129 / −0 строк |
| `src/drivers/platform_scheduler_latency.gsl` | CPL3 premap/failure/retry/release для двух владельцев | +48 / −0 строк |
| `tools/host/platform_check.py` | Проверка точной последовательности и машинного доказательства | +75 / −0 строк |
| `tools/host/qemu_acceptance.py` | Ожидаемое число инъекций SAFE-04 | +2 / −1 строка |
| `docs/stages/KERNEL_STAGE_464.md` | Отчёт этапа | создан, 46 строк |
| `docs/reports/control-center/SAFE-04-SYSCALL35-PAGE-TABLE-PMM-FAIL-464.md` | Решение и доказательства карточки | создан, 9 строк |
| `work/control-center/SAFE04-SYSCALL35-PAGE-TABLE-PMM-FAIL-464.json` | Карточка Центра разработки | создан, 12 строк |
| `docs/roadmap/KERNEL_CHECKLIST.md` | Текущая точка и история syscall 35 | +2 / −2 строки |
| `docs/roadmap/KERNEL_ROADMAP.md` | Текущая точка roadmap | +1 / −1 строка |
| `CHANGELOG.md` | История реализации этапа | +6 / −0 строк |
