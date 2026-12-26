# Этап 1032 — SAFE-09: привязка BOOT.MAN к EFI-образу

**Статус: PASS в ограниченной UP/QEMU-приёмке. SAFE-09, критерий 4 остаётся частичным и открытым.**

Предэтапный Office snapshot: 2400b7f74b17c011a86a56b4511beabf8897b916 (backup/stage-snapshots).

## Изменение

Для профилей рабочего стола и порядка загрузки компилятор встраивает точные байты BOOT.MAN в BOOTX64.EFI. До ExitBootServices UEFI читает внешний BOOT.MAN, сравнивает длину и все байты с экземпляром внутри EFI, закрывает файловые дескрипторы и отказывает при несовпадении. Отказ получает маркер BOOT-MANIFEST-001; ядро не запускается.

Путь сравнения сохраняет RSI/RDI согласно x64 UEFI ABI и явно очищает DF перед cmpsb.

Build добавил tamper-профиль: он изменяет один байт только во внешнем BOOT.MAN на диске/ESP, оставляя вложенную копию в EFI неизменной. QEMU acceptance получил отдельные узкие режимы положительного и отрицательного контроля, чтобы завершать проверку ровно на нужной границе.

## Приёмка

Среда: QEMU 11.1, q35/TCG, UP, 128 MiB.

1. **Нетронутый манифест:** python -X utf8 tools/host/build.py --platform-case 'порядок-загрузки' --out TEMP/stage1032-manifest-good; затем python -X utf8 tools/host/qemu_acceptance.py --build TEMP/stage1032-manifest-good --expect-manifest-acceptance --timeout 90.
   - PASS: BOOT: manifest loaded → BOOT: ExitBootServices OK → KERNEL: ready.
   - Образ SHA-256: f13e02061a981aa57746d284a3ad28cd30c0777809903b0529bf04a8542a292f.
   - Манифест SHA-256: 827b4ce15a72cc334588d365d4aece26eb1e40eb9078997f3901857fb7ed04c.

2. **Подменённый внешний манифест:** python -X utf8 tools/host/build.py --platform-case 'рабочий-стол' --тест-подмены-манифеста --out TEMP/stage1032-manifest-tamper-r2; затем python -X utf8 tools/host/qemu_acceptance.py --build TEMP/stage1032-manifest-tamper-r2 --expect-manifest-rejection --timeout 90.
   - PASS отказа: BOOT: manifest differs from embedded trusted copy → BOOT: FAILED.
   - ExitBootServices не вызван, KERNEL: ready не появляется.
   - Образ SHA-256: 24c36f0c7221413d8f915d575d26e49d9170174f9c029aac51bc8abc01418d18.

Сборка и QEMU-отчёты сохранены под TEMP/stage1032-manifest-good и TEMP/stage1032-manifest-tamper-r2; журналы команд — в work/stage1032-*.log.

## Файлы этапа

| Файл | Строк в текущем файле | Назначение |
|---|---:|---|
| src/kernel/arch/x86_64/platform_codegen.py | 4730 | Встраивание манифеста в EFI-образ. |
| src/boot/uefi/x86_64/uefi_entry.S | 2043 | Проверка побайтного совпадения до handoff. |
| tools/host/build_impl.py | 1302 | Tamper-образ и диагностика хешей. |
| tools/host/qemu_acceptance.py | 8377 | Положительная и отрицательная QEMU-приёмка. |
| docs/architecture/FILE_SERVICE_CONTRACT.md | 166 | Обновление границы SAFE-09 критерия 4. |
| docs/roadmap/KERNEL_CHECKLIST.md | 2376 | Этап 1032 и открытый статус критерия. |
| docs/roadmap/KERNEL_ROADMAP.md | 816 | Текущая проверенная точка. |
| CHANGELOG.md | 13190 | Запись результата этапа. |

## Граница результата

Проверено точное соответствие внешнего манифеста копии внутри конкретного EFI-образа и fail-closed отказ при изменении только внешнего файла. Это **не** доказывает личность издателя и не является проверкой Secure Boot. Если одновременно заменить EFI и внешний манифест, криптографический trust anchor текущим этапом не подтверждён; Secure Boot в этих QEMU-сценариях не включался.

Отдельный полный boot-order прогон достиг KERNEL: halt, но затем завершился ошибкой старого общего host-проверяющего capability survived cleanup. Он не засчитан как PASS общей приёмки; для этой задачи использованы только два ограниченных сценария с явно перечисленными маркерами.

Следующий шаг SAFE-09: определить и реализовать подлинную проверку издателя/доверенный anchor для пакетов и обновлений, затем гостевую матрицу отказа до публикации и запуска. Физический тестовый ПК недоступен.
