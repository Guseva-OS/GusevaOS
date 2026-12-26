# Этап 758 — DEV-04: сквозной нативный PMM/GSL DMA lifecycle

**Дата:** 27 ноября 2026 года  
**Результат:** PASS для нативного GSL/PMM контракта; DEV-04 остаётся частичным.

## Что проверено

В `tests/kernel/test_platform.py` добавлен отдельный targeted test, который компилирует актуальные GSL-действия PMM и DMA в native harness и связывает их в один сценарий:

1. PMM выделяет кадр `0x01005000` ниже границы 64 МиБ и обнуляет его.
2. DMA domain публикует контекст, а GSL отображает кадр read-only в IOVA `0x07000000`.
3. Активация без completion token отклоняется. Пока домен активен, попытка unmap отклоняется без изменения таблиц.
4. После карантина снятие контекста без completion token отклоняется, а PMM продолжает учитывать кадр как занятый.
5. GSL очищает leaf; только после передачи completion token контекст снимается, PMM возвращает кадр, а domain освобождается.
6. Повторное выделение получает тот же кадр и снова выдаёт нулевую страницу.

Targeted test завершился **1/1 PASS**; transcript: `TEMP/stage758-pmm-dma-native.log`.

## Команда проверки

```powershell
python tests/kernel/test_platform.py PlatformTests.test_pmm_dma_mapping_quarantine_unmap_and_return
```

**Предэтапный Office Git snapshot:** `3660dc3f27b11f1f762bb050551dbf6e2df9f24f` (`backup/stage-snapshots`).

## Границы доказательства

Это нативный тест GSL-действий и порядка вызовов. Completion token в harness подаётся тестом; тест не запускает VT-d QI и не доказывает, что production caller передаёт его только после реального hardware WAIT. Не проверены гостевой teardown, физическая DMA, Bus Master, NIC RX/TX, конкурентная выдача/освобождение, полная K8-регрессия и физическое устройство. Stage 757 отдельно подтвердил гостевое создание mapping, но не этот teardown. DEV-04 и UI-09 остаются открытыми.

## Файлы

Назначение, количество строк и размер каждого изменённого файла и test transcript — инвентарь этапа (материал в рабочем архиве).
