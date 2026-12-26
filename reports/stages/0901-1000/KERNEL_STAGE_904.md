# Этап 904 — SAFE-09 prerequisite: контракт файловой службы

**Результат:** архитектурный контракт FS-01 определён; SAFE-09 остаётся открытым. На этом этапе не создавались runtime file service, block driver или дисковый формат.

## Основание и резерв

- Предэтапный Office Git snapshot: `53d7514b0361c0e436323d4018e49a55a0fa2b35`.
- Каноническая папка: `<локальная папка>`.
- Пункт SAFE-09 расположен раньше DEV-04 в `docs/roadmap/KERNEL_CHECKLIST.md` и прямо зависит от появления файловой службы.

## Инвентаризация

- В `src/` нет runtime файловой службы, блочного driver, VFS, volume manager или файлового формата.
- Наличие UEFI `SimpleFileSystem` на этапе загрузки не доказывает runtime доступ: чтение загрузочных файлов завершается до `ExitBootServices`.
- `docs/architecture/INSTALLED_OS_STORAGE.md` фиксирует подтверждённое направление личного логического тома и разных областей данных, но оставлял файловый ABI, формат и механизм установки открытыми.
- Следовательно, SAFE-09 пока нельзя проверять как реализованный доступ к дисковым объектам.

## Результат этапа

Добавлен FS-01 contract (материал в рабочем архиве): разделены полномочия ядра и владение форматом файловой службой; описаны profile/system/app/cache/temp spaces, object handles, revoke generations, ограничения обхода, атомарное обновление пакетов и восемь будущих гостевых критериев SAFE-09. Дисковый wire format и IPC syscall ABI намеренно остаются открытыми до этапов block I/O и выбора формата.

## Приёмка и границы

Сверены checklist, storage design и текущие исходники. Это документированный prerequisite, не PASS файловой системы и не закрытие SAFE-09. Нативные/QEMU тесты не запускались: в runtime кода нет, которому можно было бы адресовать такой тест.

Следующий необходимый этап — выбрать/зафиксировать минимальный block-device runtime, затем реализовать и гостево проверить read-only block service. Только после появления этого предусловия безопасно переходить к runtime операциям SAFE-09.

## Файлы этапа

| Файл | Изменение | Строки |
|---|---|---:|
| `docs/architecture/FILE_SERVICE_CONTRACT.md` | Создан семантический контракт FS-01 | 91 lines total |
| `docs/architecture/INSTALLED_OS_STORAGE.md` | Уточнён статус контракта/runtime | 182 lines total |
| `docs/stages/KERNEL_STAGE_904.md` | Отчёт этапа | 38 lines total |
| `docs/reports/control-center/SAFE-09-FILE-SERVICE-CONTRACT-904.md` | Отчёт Control Center | 23 lines total |
| `docs/roadmap/KERNEL_CHECKLIST.md` | Зафиксирован stage904; SAFE-09 оставлен open | 1082 lines total |
| `docs/roadmap/KERNEL_ROADMAP.md` | Обновлена текущая точка | 327 lines total |
| `CHANGELOG.md` | Запись результата | 5938 lines total |
