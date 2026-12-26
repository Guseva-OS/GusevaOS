# Этап 511 — SAFE-05: PTE-проверки и CPL3 copy-in

**Дата:** 21 ноября 2026 года  
**Статус:** PASS для ограниченного нативного профиля; SAFE-05 остаётся в работе.  
**Предэтапный резерв Office Git:** `39b5a3cd2ca5c5fcd874fecc276e8f79bb984c3d`.

## Результат

Расширен SAFE-05 differential fuzz: к PTE-проверкам IPC read/write добавлен прямой вызов `диспетчер_копировать_из_пользователя`, используемый при чтении CPL3 descriptor и аргументов, в том числе syscall 63/68. Модель проверяет права Present/User, соответствие PTE и reverse map, переходы между страницами и допустимую длину copy-in до 3072 байт.

При проверке границ обнаружено, что `length + 7` могло переполниться до нуля/малого значения и разрешить oversized copy-in без проверки всего диапазона. GSL теперь ограничивает исходную длину 1..3072 до округления. Для каждого кейса fuzz сравнивает результат с oracle; успешная операция обязана точно скопировать байты в kernel scratch и обнулить только хвост последнего слова, отказ обязан оставить scratch без изменений. Отдельно контролируется неизменность PTE, reverse map, карт отображений и данных исходных кадров.

## Проверка

```powershell
python tests/kernel/test_process_policy.py --safe05-seed 0x534146453035 --safe05-iterations 4096 --safe05-timeout 60
```

Итог: **PASS**, полное выполнение 31,566 с.

- Seed copy/PTE: `0x534146156470`; 4096 сравнений для IPC read, 4096 для IPC write, 4096 для CPL3 copy-in.
- 12 явных oversized/overflow отказов: 8 для read/write и 4 для copy-in. При отказе copy-in scratch не меняется.
- Повторно прошли GUP1: 12 288 сравнений; `user_range`: 4096; манифест/DAG: 4096 итераций / 12 288 сравнений.
- Проверки границ, malformed GUP1, частичного rollback, создания процесса и полной очистки — PASS.
- Обычный `unittest` loader обнаружил 1 тест в `test_process_policy.py`; файл входит в `python -m unittest discover -s .\tests\kernel -v`. Полный набор тестов не запускался.

Это native-исполнение скомпилированного GSL на Windows. QEMU и образ ОС не запускались; SMP, гостевой путь и остальные публичные syscall не подтверждены этим этапом.

## Файлы и изменения

- `src/kernel/core/platform_runtime.gsl` — предел исходного размера copy-in до округления и комментарий; относительно предэтапного снимка **+2 / −1 строки**.
- `tests/kernel/test_process_policy.py` — экспорт copy-in GSL-действия, oracle копирования и проверка scratch/исходных страниц; относительно снимка **+71 / −8 строк**.
- `docs/stages/KERNEL_STAGE_511.md` — этот отчёт.
- `docs/reports/control-center/SAFE-05-COPYIN-PTE-FUZZ-511.md` — запись этапа для Control Center.
- `docs/roadmap/KERNEL_CHECKLIST.md`, `docs/roadmap/KERNEL_ROADMAP.md`, `CHANGELOG.md` — сводка, статус и история этапа.
- Успешный запуск не создавал дополнительных бинарных артефактов; временный образ и QEMU не использовались.
