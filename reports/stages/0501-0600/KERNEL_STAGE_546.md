# Этап 546 — SAFE-05: нативная проверка CPL3-дескриптора syscall 68

**Статус:** PASS в указанной native-границе. SAFE-05 остаётся открыт.

## Архитектурное решение

**Какую проблему решаем?** Syscall 68 принимает пакет GUP1 и descriptor из CPL3. Проверить только начало descriptor недостаточно: последний qword может оказаться в другой, незамапленной странице. Кроме того, descriptor не должен назначать полномочия запускаемому компоненту.

**Почему выбран этот подход?** Native harness вызывает скомпилированное GSL-действие `p_spawn_uploaded_gup1`. Descriptor размером 40 байт пересекает PTE 511/512; проверяются полный copy-in, права обеих страниц и последующая проверка package range. Тест намеренно останавливается до валидного GUP1 и создания потомка.

**С чем связан механизм?** Полномочие `start_service`, PTE-aware CPL3 copy-in, reverse/frame map, формат GUP1, политика нулевых requested rights, запуск компонента и IPC-маршрут READY. Обоснование политики добавлено в реестр архитектурных решений (материал в рабочем архиве).

**Что сломается при удалении или изменении?** Неполная проверка descriptor может принять смесь доступного и недоступного ввода. Ненулевые requested rights позволят недоверенному caller повышать полномочия дочернего компонента. Отсутствие проверки package range откроет чтение незамапленной или чужой памяти.

## Реализация и приёмка

- Native harness вызывает реальное GSL-действие `p_spawn_uploaded_gup1`.
- 256 воспроизводимых сценариев на seed `0x534146453035`: descriptor на границе PTE, `Present/User`, supervisor/no-user, повреждённый reverse map и frame map, misalignment и выход за границу CPL3.
- 76 случаев полностью скопировали descriptor через границу. Проверены последующие отказы: короткий GUP1 (`IPC_BAD_MESSAGE`), недоступный package range (`IPC_BAD_POINTER`) и ненулевые requested rights (`IPC_DENIED`).
- В 180 отказах чтения descriptor весь kernel state/scratch и исходный CPL3-буфер остались неизменными. После чтения корректного descriptor меняются только первые 40 байт scratch; новый компонент не создаётся.
- Предэтапный Office Git snapshot подтверждён: `4dd41e0e8425baba21910040ab18222c98dcc385`.

## Проверка

```powershell
python -X utf8 tests/kernel/test_process_policy.py --safe05-seed 0x534146453035 --safe05-iterations 4096 --safe05-timeout 60
```

**Результат:** PASS, Windows native / Clang / rust-lld, 25,301 с при лимите 60 с. Все повторные серии GUP1 (12 288 сравнений), `user_range` (4096), manifest/DAG (12 288), syscall 37, 47, 49, 17, 18, 7, 8, 55, rollback и cleanup также PASS.

## Границы доказательства

Это native исполнение скомпилированного GSL. Гостевой syscall 68 с descriptor PTE-hole и retry отдельно подтверждён этапом 540. Этап 546 не проверяет успешный запуск валидного CPL3-пакета; он останавливается до чтения пакета и создания потомка. Не проверялись конкурентное изменение PTE, SMP, все публичные syscall и полная K8-регрессия.

## Файлы этапа

| Файл | Строк | Изменение от начала этапа | Назначение |
|---|---:|---:|---|
| `tests/kernel/test_process_policy.py` | 1421 | +79 / −2 | Нативный fuzz syscall 68; diff относительно snapshot 546. |
| `docs/architecture/РЕЕСТР_АРХИТЕКТУРНЫХ_РЕШЕНИЙ.md` | 61 | +11 / −0 | Решение о запрете назначения прав через CPL3 descriptor. |
| `docs/roadmap/KERNEL_ROADMAP.md` | 1 | обновлена сводка | Текущая подтверждённая точка SAFE-05. |
| `docs/roadmap/KERNEL_CHECKLIST.md` | 818 | обновлена сводка | Результат и границы этапа. |
| `CHANGELOG.md` | 3516 | +7 / −0 | История этапа 546. |
| `docs/stages/KERNEL_STAGE_546.md` | 45 | новый | Полный отчёт этапа. |
| `docs/reports/control-center/SAFE-05-SYSCALL68-NATIVE-FUZZ-546.md` | 7 | новый | Краткий отчёт карточки Control Center. |
