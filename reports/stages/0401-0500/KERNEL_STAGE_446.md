# Этап 446 — SAFE-04: запрет каталогового запуска без полномочия

**Статус: PASS в целевом CPL3/QEMU-профиле; SAFE-04 остаётся открытым.**

## Цель

Проверить, что syscall 30 (запуск пакета из доверенного каталога) требует `start_component` независимо от syscall 63 и загрузки пакета через syscall 68. CPL3-компонент без полномочий вызывает syscall 30 с номером пакета 1 и нулевыми дополнительными аргументами. Ожидается `IPC_DENIED` до создания дочернего компонента.

## Результат

- CPL3-дочерний компонент получил `IPC_DENIED` на syscall 30 и завершился с контрольным кодом `44601`; родитель получил этот код как при первом, так и при повторном syscall 62 wait.
- В том же запуске сохранены отрицательные проверки syscall 63, 68 и 62 из этапов 443–445.
- QEMU acceptance: PASS, профиль `component-run-args-wait`, QEMU 11.1.0, q35, TCG, 128 МиБ, 1 CPU.
- Один исходный компонент, два запуска-потомка, возвращено 33 страницы; `contained_faults=0`, остаточные capabilities, requests, device leases и object references — 0.
- Образ SHA-256: `bb683d973571fc80172342e23daf7dd3795ffa6dc32f696c4ff634e8b293e45b`.
- EFI SHA-256: `05bb3b7e4efed5512517f3706aaba1ef4edec65dcfa0a75785b1b6304638c2a5`.
- Предэтапный Office Git backup: `6df60220316810357e770544c55e9b5ef442fc7b`.

## Изменения исходников

- `src/apps/проверка_аргументов_запуска.gsl` — проверяющий CPL3-компонент, 27 строк; относительно предэтапного снимка +4/−1 строки.
- `src/drivers/platform_worker.gsl` — ожидание нового контрольного кода; +2/−2 строки в файле на 1443 строки.

Сборка: `python -X utf8 tools/host/build.py --out TEMP/stage446-syscall30-denied --platform-case component-run-args-wait`.
Приёмка: `python -X utf8 tools/host/qemu_acceptance.py --build TEMP/stage446-syscall30-denied --timeout 60`.

## Границы

Это адресная проверка авторизации одного syscall на одном CPU, а не закрытие SAFE-04, SMP или полной регрессии K8. ABI не менялся. Артефакты находятся в `TEMP/stage446-syscall30-denied/`.
