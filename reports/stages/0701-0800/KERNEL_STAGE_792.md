# Этап 792 — FAIL-06: второй software panic call site

**Статус:** software panic с причинами 254 и 255, а также аппаратный `#UD` прошли отдельные headless QEMU-профили. FAIL-06 остаётся частичным.

## Резерв и карточка

- Предэтапный Office Git snapshot: `ac0a11cde302798046b8b3dadf626ba6929905a7` (`office/backup/stage-snapshots`).
- Работа продолжена в существующей карточке Control Center `FAIL-06-KERNEL-PANIC-DUMP-692`, связанной с пунктом `FAIL-06`; новая карточка не создавалась.

## Что изменено

- Для `--kernel-panic-software-test` добавлен параметр `--kernel-panic-software-reason 254|255`. Эти значения соответствуют двум существующим GSL-вызовам `kernel_panic`; по умолчанию сохраняется 254.
- Причина записывается в `build-report.json`, входит в ожидаемые значения QEMU-теста и проверяется одновременно в UART и бинарном GUSPAN2.
- Вариант reason 255 получает отдельный стандартный каталог сборки, чтобы не перезаписывать профиль с причиной 254.

## Проверки

- `py_compile` для host-сборщика, exception codegen и QEMU-теста — PASS.
- Software reason 254: свежая сборка и headless QEMU PASS; GUSPAN2/VALID002, источник software, reason `0xFE`, stack snapshot 416 байт, fingerprint совпадает, CPU `HLT=1`.
- Software reason 255: свежая сборка и headless QEMU PASS; GUSPAN2/VALID002, источник software, reason `0xFF`, stack snapshot 416 байт, fingerprint совпадает, CPU `HLT=1`.
- Hardware regression: свежая сборка и headless QEMU PASS; vector 6, `source_kind=exception`, snapshot 248 байт, fingerprint совпадает, CPU `HLT=1`.
- Все три дампа относятся к fingerprint `bd32b67faa34fff473d9443b331ce7240440f3f98fac0394c0bd53cbd7dc299d`.
- Software 254 EFI/image SHA-256: `ecda36e12f2af5aa563e7e9b7d48ebe32452420b6d6818dc312b83d6878be26c` / `4ec1a63d48015eb1e43506280b0890f2545b2d3f9a7a6065ef1b7383896cd986`.
- Software 255 EFI/image SHA-256: `bc1a1b2db47e1073566c4f5303c0d2cbfdd1ba9133d40ab1d164884b15629359` / `aec577330cdad8c0bedb52f9d1e16ab8498e66230408f894f8532d3ca52d1f70`.
- Hardware EFI/image SHA-256: `09eb2b5008787acf36748ef601903573d64019bff703264cd164589e9414eb2d` / `f0b61e7babaacb0f9f5607b658cdf824d4bc1eb4a1b6d2a52442ab5a4f813540`.
- Артефакты и QEMU-записи: `reason 254` (материал в рабочем архиве), `reason 255` (материал в рабочем архиве), `hardware #UD` (материал в рабочем архиве). QEMU работал с отключённым дисплеем.

## Границы результата

Этап проверяет формирование GUSPAN2 для двух известных кодов software panic и сохраняет регрессию аппаратного `#UD`. Он не подтверждает, что реальные ветви приложения, вызывающие 254 и 255, достижимы в обычной работе: QEMU-профиль непосредственно вызывает общее GSL-действие `kernel_panic`. Не проверены остальные причины, x87/SSE, авария panic handler и общая K8-регрессия. FAIL-06 не принят.
