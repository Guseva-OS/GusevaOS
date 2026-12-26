# Этап 488 — SAFE-04: конфликт частично перекрывающихся Port-деклараций

**Дата:** 21 ноября 2026 года  
**Статус:** целевой этап принят Codex; SAFE-04 остаётся в работе.

## Результат

В профиле `ожидание-многих` добавлены разные Port-декларации: индекс 4 покрывает диапазон `[244,246)`, индекс 6 — `[243,245)`. Они пересекаются только по порту 244. CPL3 сначала получает lease индекса 4 и проверяет отказ для 6 (`IPC_FULL`), затем освобождает его и успешно получает lease 6. Пока активен lease 6, обратная выдача lease 4 также отклоняется как `IPC_FULL`. После этого тест освобождает lease.

Проверки входят в assertions 310–315. Индекс ресурса 5 для соседней квотной проверки перемещён на порт 246, чтобы тестовые диапазоны квоты не конфликтовали с проверяемой парой. Индексы каталога за концом обновлены на 7 и 8. Ядро и syscall ABI не менялись; тестовые порты не адресуются операциями I/O.

Первый прогон после расширения ресурса 4 выявил пересечение тестового ресурса 5 с квотным набором и завершился assertion 293. Адрес квотного ресурса перемещён на порт 246. Финальная свежая сборка и QEMU-приёмка прошли.

## Проверка

- Предэтапный Office Git backup: `65454257453f30e129a1ed3e1935c4d1b594d767`, ветка `backup/stage-snapshots`, метка `488 — конфликт частично перекрывающихся Port-деклараций`.
- Сборка: `python -X utf8 tools/host/build.py --out TEMP/stage488-port-range-conflict --platform-case ожидание-многих` — PASS.
- QEMU: `python -X utf8 tests/kernel/test_boot.py --build TEMP/stage488-port-range-conflict --timeout 60` — PASS, QEMU 11.1/q35/TCG/128 МиБ/1 CPU.
- Два компонента завершены, 40 страниц возвращены, faults и остаточные capabilities/IPC requests/device leases/object references — 0; IRQ events/acks — 1/1.
- Образ SHA-256 `afa232bf1358866d5cf4a3f22cedf8748309570c2eb89a20454d6c4f84bab08e`; EFI SHA-256 `a159acff72b9857c9ba76e89c59ab4f6ea141c1dba91c82707435a488d6f4ecb`.
- Артефакты и отчёты: `TEMP/stage488-port-range-conflict/`.

## Границы

Проверена одна пара частично перекрывающихся Port-деклараций в одном CPL3/QEMU-профиле на одном CPU. Полный SAFE-04, K8, SMP и физическое оборудование не проверялись.

## Файлы и объём

Созданы: этот отчёт этапа — 30 строк; `docs/reports/control-center/SAFE-04-PORT-DECLARATION-OVERLAP-488.md` — 21 строка. Обновлены `src/drivers/platform_device.gsl` (705 строк), `src/kernel/core/platform_acceptance.gsl` (1664), `CHANGELOG.md` (3165 строк), `docs/roadmap/KERNEL_ROADMAP.md` (328) и `docs/roadmap/KERNEL_CHECKLIST.md` (754).

