# Этап 577 — SAFE-05: гостевая регрессия поверхности после RO/NX политики

**Дата:** 22 ноября 2026 года  
**Статус:** PASS в целевом QEMU/CPL3-профиле `surface`; SAFE-05 остаётся открытым.

## Цель

После этапа 574 syscall 49 допускает источники `Present+User+NX` с правами RO или RW. Нужна гостевая проверка, что изменение не сломало обычный RW/NX путь и прежние запреты на исполняемые страницы, неверную геометрию и недоступные PTE.

## Результат

- Свежая сборка `--platform-case surface` и QEMU 11.1.0, q35/TCG, 128 МиБ, 1 CPU — PASS.
- Экран 1280×800 принят. Положительный syscall 49 с CPL3 surface и cross-PTE descriptor прошёл; отказ на descriptor PTE-hole сохранил целевой framebuffer пиксель.
- Повторно прошли проверка RO+X pixel source refusal, invalid format/geometry, overflow, unaligned descriptor и пределы геометрии. Скриншот и screen acceptance подтверждены в boot report.
- CPL3-компонент запущен и очищен: `faults=0`, освобождено 28 страниц по ledger, остаточные capabilities/requests/device leases/object references — 0.
- Образ SHA-256: `9fb1b4c78686889264f43f39afd20eec00ca96b7289cb915b0fd136770a0ae13`.

## Проверки и границы

- `python -X utf8 tools/host/build.py --out TEMP/stage577-safe05-surface-qemu --platform-case surface` — PASS.
- `python -X utf8 tests/kernel/test_boot.py --build TEMP/stage577-safe05-surface-qemu --timeout 180` — PASS.
- Это гостевая регрессия RW/NX поверхности и отказов RO+X/ошибок. RO/NX pixel source в QEMU не проверялся: действующий CPL3 test setup не создаёт такую PTE; RO/NX позитивный путь подтверждён native этапами 574–576.
- Один CPU; SMP, конкурентное изменение PTE и полная K8-регрессия этим этапом не проверены. SAFE-05 остаётся открытым.

## Архитектурный смысл

1. **Проблема.** Изменение разрешённых PTE для syscall 49 может нарушить существующие гостевые ограничения или framebuffer atomicity.
2. **Выбор.** Проверять собранный текущий образ CPL3/QEMU-профилем `surface`, включая положительный render, invalid descriptors, RO+X refusal и PTE-hole sentinel.
3. **Связи.** Syscall 49, PTE User/NX, descriptor geometry, display capability, GOP framebuffer и host/QEMU screen acceptance.
4. **Если убрать или изменить.** Без гостевой регрессии native результаты не докажут, что реальный CPL3/IDT/GOP путь остаётся совместим после изменения политики страниц.

## Резерв и файлы

Предэтапный Office Git snapshot: `3c04ab06fbf4befe770ea99434e4d6edbd85a17f` (`577 SAFE-05 syscall49 guest surface regression after RO source policy`). Полный реестр артефактов с размерами/строками: манифест этапа (материал в рабочем архиве).

Сводка и ведомость изменённых файлов — в отчёте Control Center (материал в рабочем архиве).
