# Этап 579 — SAFE-05: syscall 49 читает RO/NX поверхность через две PTE

**Статус:** PASS в целевой CPL3/QEMU-проверке; SAFE-05 остаётся открытым.

## Задача

Объединить две ранее раздельно проверенные гарантии: гостевой syscall 49 читает пиксели из User/RO/NX-памяти, а весь пиксельный диапазон может пересекать две динамические PTE.

## Изменения

- Тестовый `surface` профиль резервирует соседнюю динамическую страницу компонента. До запуска CPL3 обе PTE проверяются на точное сочетание `Present+User+RO+NX`; пиксельные слова записываются через физические кадры до снятия RW.
- CPL3 передаёт syscall 49 диапазон из 8 байт, начинающийся по VA `34360823804` (страница 264, смещение 4092) и продолжающийся в странице 265. Размер, формат и геометрия валидны; публичный ABI и обычный allocator не меняются.
- Host-приёмка проверяет код возврата, marker и два пикселя на QEMU screenshot.

## Приёмка

- Сборка: `python -X utf8 tools/host/build.py --out TEMP/stage579-safe05-cross-pte-ro-nx --platform-case surface` — PASS.
- QEMU: `python -X utf8 tests/kernel/test_boot.py --build TEMP/stage579-safe05-cross-pte-ro-nx --timeout 180` — PASS, QEMU 11.1.0, q35/TCG, 128 МиБ, 1 CPU.
- Отчёт гостя: обе PTE `Present+User+RO+NX`, syscall 49 вернул 0, marker=1. QEMU screenshot подтвердил пиксели (902,300) и (903,300), прочитанные с разных страниц.
- Предыдущий RO/NX single-PTE positive path, RW/NX, RO+X denial, PTE-hole atomicity, geometry/format и cross-PTE descriptor проверки сохранены.
- CPL3 faults: 0. Возвращено 30 страниц; общий счётчик совпал с release ledger. Остаточные capabilities, IPC requests, device leases и object references: 0.
- SHA-256 образа: `2e0206539cf14f4903ccd7826c4d0e4052e7fd21713986facd493f94ae26d218`.

## Границы результата

Проверен один компонент на одном CPU. Этап не подтверждает конкурентное изменение PTE, SMP, полную K8-регрессию или завершение SAFE-05.

## Резервная точка и артефакты

Предэтапный локальный архив 12 исходных/учётных файлов: `TEMP/stage579-prebackup.zip`, SHA-256 `462c05875fa6e82e033eebe25849dbc85d725ee353a51effe2c903b52fa930b8`. Сборка, QEMU screenshot и отчёты находятся в `TEMP/stage579-safe05-cross-pte-ro-nx/`; реестр артефактов: манифест этапа (материал в рабочем архиве).

Отчёт для карточки Control Center: SAFE-05 syscall 49 RO/NX cross-PTE (материал в рабочем архиве).
