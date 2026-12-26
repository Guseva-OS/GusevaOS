# Этап 499 — SAFE-04: повторная QEMU-приёмка диапазонной очистки `p_reap`

**Дата:** 21 ноября 2026 года  
**Статус:** целевая регрессия PASS; SAFE-04 остаётся в работе.

## Результат

После изменений очистки device lease этапа 498 заново собран и выполнен существующий CPL3/QEMU sweep `safe04-reap-generated-sweep`. Проверка не вводит новый алгоритм: она подтверждает, что актуальная общая очистка компонентов сохраняет уже принятый диапазонный сценарий `p_reap`.

Гостевой компонент сгенерировал 512 диапазонов, покрыв все 512 начальных позиций PTE; длины циклически менялись от 1 до 16 страниц. Записано и прочитано 4352 страницы. `p_reap` вернул 4898 страниц; число выделений совпало с числом освобождений. Остаточных компонентов, ресурсов и ссылок нет; faults — 0; PMM оставил одну bootstrap-страницу.

## Проверка

- Предэтапный снимок Office Git: `fc81ca709c71679456921a11d02785f4dba7933c`, ветка `backup/stage-snapshots`.
- Сборка: `python -X utf8 tools/host/build.py --platform-case safe04-reap-generated-sweep --out TEMP/stage499-safe04-reap-after-irq-cleanup` — PASS.
- QEMU: `python -X utf8 tools/host/qemu_acceptance.py --build TEMP/stage499-safe04-reap-after-irq-cleanup --timeout 180 --ram 128` — PASS; QEMU 11.1.0, q35/TCG, UEFI, 128 МиБ, 1 CPU; гость штатно остановлен.
- Машинный отчёт: 512 PTE-позиций, 4352 чтения/записи страниц, checksum `2065372181760`, выделено/освобождено `4898/4898`, faults `0`, утечек компонентов и ресурсов `0`.
- EFI SHA-256: `fc178875179104cc588c7dbe830a61a81d2d5877261fadf9cef647658a1bc5d1`.
- Образ SHA-256: `6e1e8aa30890bef7f773c8b95f29fd5f20d68310b8ceadb60fa7579a26a22f5f`.
- Артефакты: `TEMP/stage499-safe04-reap-after-irq-cleanup/`; `boot.log` — 4978 строк, `build-report.json` — 201, `platform-report.json` — 23.

## Границы результата

Это повторная проверка конкретной диапазонной очистки на одном CPU, а не новая реализация и не полная регрессия K8. Она не закрывает SAFE-04 в целом и не подтверждает SMP или физическое оборудование. Исходники ядра этим этапом не менялись.

## Файлы

- Созданы: `docs/stages/KERNEL_STAGE_499.md` — 19 строк; `docs/reports/control-center/SAFE-04-REAP-RANGE-REGRESSION-499.md` — 3 строки.
- Изменены: `CHANGELOG.md` — 2239 строк; `docs/roadmap/KERNEL_ROADMAP.md` — 180 строк; `docs/roadmap/KERNEL_CHECKLIST.md` — 704 строки.
