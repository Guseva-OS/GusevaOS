# Этап 1037 — SAFE-09: read-only отображение встроенных GUP-пакетов

**Статус: ограниченный UP/QEMU PASS; SAFE-09 и критерий защиты системных объектов остаются открытыми.** Этап проверяет, что точные байты GUP-пакетов, встраиваемых в текущий EFI kernel image, находятся в PE-секции без записи/исполнения и в гостевых таблицах страниц отображены как supervisor RO/NX. Это подтверждает защитное свойство текущего образа, но не полный запрет замены файлов в будущем системном хранилище.

Предэтапный Office snapshot: `6ffc9fcd1e95e0d6219bf5d3ff9032133c715e30` (`office/backup/stage-snapshots`). Продолжена карточка `SAFE-09-FS01-950`. Единственная рабочая папка проекта — `<корень проекта>`. Физический тестовый ПК недоступен.

## Результат

- Добавлен разбор PE raw section bounds и сопоставление каждой записи `.gup` из сгенерированного `platform_stubs.S` с точным вхождением в сырой EFI image.
- Проверка требует точного числа вхождений, допустимого raw-range и read-only, non-executable PE section; payload должен попадать только в страницы с supervisor RO/NX отображением.
- `verify_tables` теперь включает в отчёт SHA-256, RVA, размер, страницу и разрешения каждого встроенного пакета.
- Полный desktop-profile образ: 9 компонентов, 12 GUP-пакетов. В QEMU/OVMF фактически сняты таблицы страниц работающего гостя; результат: `kernel_mappings_supervisor_only=true`, `user_accessible_kernel_mappings=false`, `writable_executable_pages=0`, `mapping_aliases=false`, `CR0.WP=true`, `EFER.NXE=true`; все 12 пакетов отмечены `supervisor RO/NX`.
- QEMU-приёмка: PASS, QEMU 11.1, q35/TCG, UP/128 MiB, exception-test vector 14; загрузчик достиг ожидаемого halt после тестового page fault. EFI SHA-256 `2a69cc66ca6847e4aa9de50b6e1554030684787f713cf156eaf144008f084c64`; образ SHA-256 `5799b722bd2680dd68ddea894a256855dcb721d52f563d3bd7e3d4bdbf0e894d`.
- Точечные тесты `tests/kernel/test_protection.py`: 8/8 PASS; включая неверные границы PE, неверное число payload-вхождений, writable-секцию и вложенный user-бит.
- Исправлена проверка IDT vector 80: она допускает подтверждённый `IST=0` в проверяемых профилях, не ослабляя остальные поля дескрипторов.

## Границы

Это статически встроенные пакеты текущего образа и фактически снятые QEMU kernel page tables. Этап не проверяет попытки CPL3 создать, заменить, усечь или переименовать системный объект; не реализует подписанный GUP-манифест/trust anchor, безопасное обновление package store, атомарную активацию поколения или rollback. Не проводились физическая аппаратная проверка, NIC/IOMMU/VT-d QI и полная K8-регрессия. Поэтому критерий 1 SAFE-09 остаётся незакрытым.

## Файлы этапа

| Файл | Назначение | Строк |
|---|---|---:|
| `tools/host/protection_check.py` | PE-секции, embedded GUP lookup и проверка отображений | 211 |
| `tools/host/qemu_acceptance.py` | Гостевой QMP capture и проверка таблиц; IDT profile correction | 8390 |
| `tests/kernel/test_protection.py` | Нативные проверки защиты таблиц и встроенных пакетов | 161 |
| `tests/kernel/test_boot.py` | Передача embedded package metadata в boot checks | 1146 |
| `docs/stages/KERNEL_STAGE_1037.md` | Отчёт этапа | 36 |
| `docs/reports/control-center/SAFE-09-SYSTEM-OBJECT-PROTECTION-1037.md` | Запись результата для Control Center | 9 |
| `CHANGELOG.md` | Запись о внедрении | 13225 |
| `docs/roadmap/KERNEL_CHECKLIST.md` | Статус критерия и ссылка на доказательства | 2381 |
| `docs/roadmap/KERNEL_ROADMAP.md` | Текущая проверенная точка | 820 |
| `docs/architecture/FILE_SERVICE_CONTRACT.md` | Граница доказанного и оставшиеся критерии | 169 |
| `TEMP/stage1037-gup-ro-desktop-exception-final3/` | Сборка, QEMU, `protection-report.json`, журналы и захваченные таблицы | артефакты |

