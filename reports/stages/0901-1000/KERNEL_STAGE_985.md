# Этап 985 — SAFE-09: READ-only receiver mapping общей страницы

**Статус: ограниченный UP/QEMU PASS.** Этап подтверждает общий механизм передачи страницы, необходимый для безопасного входного буфера службы. Он не реализует публичную файловую запись и не закрывает SAFE-09.

## Изменение

- Syscall 77 принимает маску прав: `1` — READ, `3` — READ|WRITE. Нулевая маска сохраняет прежний RW режим для совместимости; другие значения отклоняются.
- Syscall 78 строит пользовательский PTE с сохранёнными правами grant. Для READ-only grant бит RW очищен.
- IPC payload client запрашивает READ-only grant. Служба считывает маркер и не записывает подтверждение в страницу владельца.
- Приёмка сверяет receiver PTE, неизменность owner page и очистку mapping после detach/revoke.

## Проверка

- Сборка: `python -X utf8 tools/host/build.py --platform-case ipc-payload --out TEMP/stage985-shared-page-ro` — PASS.
- QEMU: `python -X utf8 tools/host/qemu_acceptance.py --build TEMP/stage985-shared-page-ro --timeout 60` — PASS; QEMU 11.1.0, q35/TCG, UP, 128 MiB.
- Образ SHA-256: `4a779fbb375fe7788cad5d103f7b7d570fa7bfe90c9d7eae5053182278865c57`.
- Гостевой PTE `9223372036856029189`; RW-бит сброшен. Receiver прочитал marker `920001`; owner page осталась со значением `0`.
- Подтверждены syscall 77 grant, syscall 78 mapping, syscall 80 detach, stale revoke syscall 79 и освобождение owner mapping. Два CPL3-компонента, faults=0, гостевой `KERNEL: halt`.
- Машиночитаемые результаты: `TEMP/stage985-shared-page-ro/platform-report.json`, `boot-report.json`.

## Границы

Не проверялись отдельный guest write-fault на READ-only PTE, публичный FS WRITE/COMMIT, полный crash recovery файлового ABI, физический носитель и полная K8-регрессия. Нулевая rights mask оставляет legacy RW совместимость; миграция старых caller-ов на явные права остаётся отдельной задачей. SAFE-09 остаётся открытым.

## Ссылки

- Контракт файловой службы (материал в рабочем архиве)
- Отчёт Control Center (материал в рабочем архиве)
- Артефакты: `TEMP/stage985-shared-page-ro/`
