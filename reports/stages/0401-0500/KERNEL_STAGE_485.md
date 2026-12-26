# Этап 485 — SAFE-04: точные границы device leases

**Статус: native platform acceptance PASS.** Проверены точные границы диапазонов Port/MMIO, размер и неизменность каталога при отказе регистрации. SAFE-04 остаётся открытым.

## Изменение

В `tests/kernel/test_platform.py` расширены граничные сценарии `p_device_access`: допустимы первый и последний байты lease, полный диапазон, а выход на один байт, нулевая длина, превышенная длина, неверный тип и значения у `U64_MAX` отклоняются. Для регистрации проверены последние допустимые Port/MMIO-диапазоны, соседние выходы за лимит, нулевая длина и неверное выравнивание. После каждого отказа проверяется, что счётчик и содержимое каталога не изменились.

Код ядра и ABI не менялись. Тест напрямую вызывает скомпилированные GSL-действия `p_device_access` и `p_register_device`; аппаратные IN/OUT и доступ к MMIO в этом native-сценарии не выполняются.

## Проверка

- Предэтапный Office Git backup: `2f2dac548c0c33d25164a305ef33df520281e8f7`, ветка `backup/stage-snapshots`.
- Синтаксис: `python -X utf8 -m py_compile tests/kernel/test_platform.py` — PASS.
- Целевой прогон: `python -X utf8 -m unittest discover -s tests/kernel -p test_platform.py -k common_objects_and_devices -v` — PASS.
- Компилятор слинковал GSL actions в host DLL; тест прогнал конфигурации на 1, 3, 7 и 32 компонентах, включая 1 500 IPC-обменов.
- SHA-256 журнала: `8330bdc138e58ce057992037be1c2e99c74bb77a4a4a86ad20417c6d2878c3eb`; журнал `TEMP/stage485-platform-native.log`.

## Ограничения

Это native acceptance границ device catalog и lease-containment. Она не является QEMU-проверкой реальных инструкций ввода-вывода, полной SAFE-04, K8 или SMP-регрессией.

## Файлы этапа

- `tests/kernel/test_platform.py`: +29/−2 строки относительно предэтапного snapshot.
- Созданы номерной отчёт и отчёт Центра разработки.
- Обновлены `CHANGELOG.md`, `docs/roadmap/KERNEL_ROADMAP.md`, `docs/roadmap/KERNEL_CHECKLIST.md`.
