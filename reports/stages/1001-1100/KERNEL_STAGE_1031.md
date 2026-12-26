# Этап 1031 — SAFE-09: аудит доверия системным пакетам

**Результат: целевая нативная проверка PASS; критерий 4 SAFE-09 остаётся частично реализованным и не принят.** Физический тестовый ПК недоступен, поэтому аппаратные утверждения не делались.

## Что подтверждено

- `syscall 30` запускает пакет по индексу kernel-owned boot catalog; пакет и набор прав выбираются ядром.
- `syscall 63` также принимает индекс boot catalog, а не указатель на произвольный пакет. `syscall 68` является отдельным upload/launch путём, проверяет границы пользовательского буфера и структуру GUP1, но не публикует пакет в активный каталог.
- `package_valid` проверяет формат и геометрию GUP1. Контейнер `GUSEVAP1` дополнительно проверяет FNV-1a для payload.
- В `tests/kernel/test_supervisor.py` добавлен отрицательный по смыслу security regression: первый байт кода в корректном пакете изменён, FNV пересчитан; текущая `bundle_valid` принимает пакет. Это показывает, что checksum не удостоверяет издателя.
- Целевая команда `python -X utf8 tests/kernel/test_supervisor.py` завершилась `OK`: 1 тест, нативная проверка bundle validation, ролей, epoch, restart backoff/limit, stale token и cleanup.

## Что не подтверждено

Нет публичного ключа издателя, подписи GUP1/манифеста, защищённого хранилища доверенных ключей, атомарной публикации подписанного active manifest или гостевого отказа подменённого пакета до запуска. Поэтому FNV нельзя считать подписью, а kernel-owned boot catalog нельзя называть полноценным обновляемым package store.

Для следующей реализации требуется отдельный форматированный дизайн trust anchor и signed package/manifest ABI. Слабый хеш или секрет, встроенный в извлекаемый образ, не будет принят как замена подписи. Тестовый ПК для QEMU здесь не нужен; физическая приёмка Secure Boot/аппаратного ключа остаётся отдельной границей.

## Файлы

- `tests/kernel/test_supervisor.py` — тестовый вектор с изменённым кодом и повторно вычисленным FNV.
- `docs/architecture/FILE_SERVICE_CONTRACT.md` — статус критерия 4 SAFE-09 и оставшаяся граница.
- `docs/roadmap/KERNEL_CHECKLIST.md` — запись этапа и статуса.
- `docs/roadmap/KERNEL_ROADMAP.md`, `CHANGELOG.md` — сводка.
- `docs/reports/control-center/SAFE-09-PACKAGE-TRUST-AUDIT-1031.md` — отчёт Control Center.

Предэтапный Office Git snapshot: `971fa8e89b75718e4f6588dcfd610148ebbebab7`, ветка `backup/stage-snapshots`.
