# Этап 409 — SAFE-04: syscall 6 send-буфер через границу PTE

**Статус:** целевой CPL3/QEMU-сценарий пройден; SAFE-04 остаётся открытым.

## Цель и сценарий

Проверить, что syscall 6 полностью проверяет пользовательский send-буфер до отправки сообщения. У CPL3-отправителя отображено 8192 байта данных. Клиент передал адрес buffer+8160 и длину 64 байта: диапазон выходит на 32 байта за последнюю отображённую страницу. Ожидаемый отказ — IPC_BAD_POINTER.

После отказа клиент отправил обычный 4096-байтовый запрос. Получатель принял его, проверил ID 77, отправителя и все 504 слова payload, затем ответил; контрольный IPC также завершился. Гостевой acceptance и host-проверка требуют маркер SAFE-04-409 и поле syscall_6_send_buffer_pte_boundary_check из platform-report.json.

## Результат и проверка

Свежая сборка и QEMU прошли:

python -X utf8 tools/host/build.py --out TEMP/stage409-send-buffer-pte --platform-case ipc-payload
python -X utf8 tests/kernel/test_boot.py --build TEMP/stage409-send-buffer-pte --timeout 180

QEMU 11.1/q35/TCG, 128 МиБ, 1 CPU. Результат PASS, cpu_halted=true; создано и завершено два CPL3-компонента (ID 65537 и 65538), возвращено 29 страниц и подтверждено равенство release ledger. contained_faults=0, allocation deltas [0, 0], остаточные capabilities, requests, device leases и object references — 0. Гостевой журнал содержит маркер этапа 409. Отчёт платформы фиксирует offset 8160, length 64, IPC_BAD_POINTER и восстановившуюся доставку корректного запроса.

Образ SHA-256: d84f50ed0cb16b4adc67f23308cc948e744386446a8ba07044b946af8f84a57c. EFI SHA-256: 45491d4fde4b0a61d46bbfb765f32ee4a860a33a2b70b78484eec9044a3b5d9c.

## Артефакты

| Файл | Содержимое | Строки / размер |
|---|---|---:|
| TEMP/stage409-send-buffer-pte/boot.log | Гостевой журнал с результатом и маркером | 156 строк, 8 910 байт |
| TEMP/stage409-send-buffer-pte/boot-report.json | Полный отчёт QEMU | 525 строк, 36 183 байта |
| TEMP/stage409-send-buffer-pte/build-report.json | Результат сборки и toolchain | 193 строки, 24 560 байт |
| TEMP/stage409-send-buffer-pte/platform-report.json | IPC-сценарии, счётчики и очистка | 102 строки, 4 497 байт |
| TEMP/stage409-send-buffer-pte/guseva-p0.img | Проверенный загрузочный образ | 17 825 792 байта |
| TEMP/stage409-send-buffer-pte/BOOTX64.EFI | Проверенный EFI-файл | 1 120 256 байт |
| TEMP/stage409-send-buffer-pte/screen.png | Снимок QEMU | 29 656 байт |

В каталоге сохранено 87 файлов: образы, пакеты, объектные файлы, журналы, снимки и отчёты.

## Предэтапный резерв

Office Git, ветка office/backup/stage-snapshots: 2f6ca0e153054c39eb98ccefa75a7f64114af7df — «Резервная точка перед этапом: 409 SAFE-04 syscall 6 send-buffer PTE boundary».

## Изменённые и созданные файлы

Изменения исходников и документации относительно указанного резервного снимка:

| Файл | Назначение | Строки |
|---|---|---:|
| src/apps/ipc_полезная_нагрузка_клиент.gsl | CPL3-отказ syscall 6 и сохранение кода проверки | +4 / −1 |
| src/kernel/core/platform_acceptance.gsl | Обязательная проверка результата и маркер этапа | +6 / −3 |
| tests/kernel/test_boot.py | Обязательный маркер свежего профиля | +1 |
| tools/host/platform_check.py | Проверка гостевого маркера и JSON-свидетельство | +8 |
| docs/roadmap/KERNEL_CHECKLIST.md | Текущая точка и запись SAFE-04-409 | +2 / -1 |
| docs/roadmap/KERNEL_ROADMAP.md | Сводка текущего результата и история этапа | +7 / -1 |
| CHANGELOG.md | Результат, границы и ссылки на доказательства | +7 |
| docs/stages/KERNEL_STAGE_409.md | Подробный отчёт этапа | 44 строки |
| docs/reports/control-center/SAFE-04-SYSCALL6-SEND-BUFFER-PTE-BOUNDARY-409.md | Краткий отчёт карточки Control Center | 19 строк |
| docs/reports/control-center/SAFE-04-SYSCALL6-SEND-BUFFER-PTE-BOUNDARY-409-REVALIDATION.md | Повторная проверка и уточнение PTE-сценария | 18 строк |
| work/control-center/stage409-task.json | Карточка/входные данные Control Center | 12 строк |

## Границы

Проверен один IPC-профиль на одном CPU. Это подтверждает адресный путь syscall 6, но не аудит всего IPC или SAFE-04. Полная K8-регрессия, SMP и конкурентное изменение PTE не проверялись. Результат не закрывает SAFE-04.

## Повторная проверка 19 ноября

При аудите сначала был неверно применён общий `user_range` из `kernel.gsl`. Активный платформенный путь syscall 6 проходит через `p_send` и `диспетчер_проверить_читаемый_диапазон`, который проверяет PTE; у пакета отображены две страницы данных. Поэтому offset 8160 начинает чтение в последних 32 байтах второй страницы и требует ещё 32 байта из следующей незамапленной PTE. Пробный offset 4064/64 оставался внутри двух страниц, получил штатный результат и не является проверкой отказа; этот прогон исключён из приёмки.

Исходный offset 8160 восстановлен из предэтапного снимка аудита `3b37123d721ff3ef6826142cbe4d66267f855d5b` и повторно проверен свежими сборкой и QEMU в `TEMP/stage409-send-buffer-pte-revalidated/`. Результат PASS, platform-report снова фиксирует offset 8160 и `IPC_BAD_POINTER`; образ совпал побайтно с первоначальным PASS: SHA-256 `d84f50ed0cb16b4adc67f23308cc948e744386446a8ba07044b946af8f84a57c`. Повторный каталог содержит 86 файлов; `boot.log` — 156 строк/8910 байт, `boot-report.json` — 525 строк/36183 байта, `build-report.json` — 193 строки/24560 байт, `platform-report.json` — 102 строки/4497 байт, EFI — 1120256 байт, образ — 17825792 байта, снимок экрана — 29656 байт. Исторические и пробные TEMP-каталоги сохранены.
