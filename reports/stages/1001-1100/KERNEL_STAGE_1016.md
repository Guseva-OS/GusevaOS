# Этап 1016 — SAFE-09 / FS-01: сгруппированная матрица OPEN path/name/volume

**Результат: ограниченный UP/QEMU PASS, 5/5 профилей.** Родительский SAFE-09 остаётся открыт.

## Что проверено

Одна кампания собрала отдельную свежую гостевую сборку для каждого профиля:

| Профиль | Гостевой результат | QEMU reads | Данные |
| --- | --- | ---: | --- |
| `nested-path` | `FS01_NESTED_PATH_READ_PASS`; `DOCS/HELLO.TXT` открыт и прочитан | 12 | 6144 Б |
| `traversal` | `FS01_OPEN_INVALID_NAME_PASS`; `../HELLO.TXT` отклонён | 6 | 3072 Б |
| `absolute` | `FS01_OPEN_INVALID_NAME_PASS`; `/HELLO.TXT` отклонён | 6 | 3072 Б |
| `empty-segment` | `FS01_OPEN_INVALID_NAME_PASS`; `DOCS//HELLO.TXT` отклонён | 6 | 3072 Б |
| `unknown-volume` | `FS01_OPEN_UNKNOWN_VOLUME_PASS`; чужой/non-active volume handle отклонён до grant attach и file-data I/O | 6 | 3072 Б |

Во всех пяти гостях: сборка и host/QEMU acceptance завершились PASS, CPU штатно остановлен, 4 CPL3-компонента, `faults=0`, QEMU writes/FLUSH=0. Hash каждого read-only fixture совпал до и после гостевого запуска. Всего QMP подтвердил 36 секторных чтений / 18 432 Б; это счётчик чтения с дискового backend, не число IPC-запросов.

Исправлена проверка ответа в `src/apps/fs01_клиент_запроса.gsl`: все варианты OPEN отправляют transaction ID `9100`; две ветки клиента ошибочно ожидали `9101`. После исправления успешный вложенный путь и отрицательные профили проверяют ответ с тем же ID, который был отправлен.

## Приёмка

- Предэтапный Office Git snapshot: `bb15cd8ce25961a21eea443f7fbc9b1183816048`.
- Запуск всей матрицы: `python -X utf8 tools/host/fs01_open_name_campaign.py --out TEMP/stage1016-open-matrix-final --qemu tools/qemu/qemu/qemu-system-x86_64.exe --timeout 45` — `all_pass=true`, 5/5.
- Профиль: QEMU 11.1.0, q35/TCG, UEFI, 128 MiB, 1 CPU.
- Образы: `nested-path` `3b93a7f05d5992d85160041dd24cd15b17482704317882f7741b58c5e851235a`; `traversal` `a6544e83ce23edf330ba8e34dfc4c8a85b925e693307c499ac1866b687fcaa87`; `absolute` `84eb7fdf6b4067e1b4fd64cbf0af7786f2ddc60de2daf385df07b92b1afd4fe1`; `empty-segment` `6ab0a723d4baba21e7d97174f1f2cb156a85adf0086d72cf76ee6c2c48414460`; `unknown-volume` `3e7d40832db93864a7e8164e079199cbf8cec3b4599ee075ec246da3c15017ce`.
- Полный отчёт кампании и логи: `TEMP/stage1016-open-matrix-final/`; независимый QEMU прогон вложенного пути: `TEMP/stage1016-nested-fix/`.

## Границы результата

Этап подтверждает только указанную read-only FAT32/QEMU матрицу на UP/TCG. Он не подтверждает полную K8-регрессию, SMP/TOCTOU, физический накопитель, восстановление после отключения питания, все варианты кодировок/нормализации путей или весь критерий SAFE-09. Эти пункты остаются открытыми.
