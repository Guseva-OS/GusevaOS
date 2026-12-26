# Этап 418 — SAFE-04: syscall 47 без полномочия чтения статистики

Статус: целевая проверка CPL3/QEMU пройдена; этап передан на проверку. SAFE-04 остаётся открытым.

## Цель

Проверить, что syscall 47 отказывает компоненту без полномочия `read_system_stats` до записи в выходной буфер и оставляет компонент работоспособным.

## Реализация и результат

- Добавлен профиль `surface-no-stats`: CPL3-компонент роли 9 получает только `display_output` (маска полномочий 16), без `read_system_stats`.
- Перед вызовом syscall 47 компонент записывает 16 контрольных 64-битных слов в доступный пользовательский буфер и запрашивает снимок размером 128 байт.
- Ядро вернуло `IPC_DENIED`. Все 16 слов сохранились; код ошибки компонента остался нулевым, маркер после проверки записан. Компонент продолжил выполнение и штатно завершился.
- Свежая host-приёмка проверяет снимок состояния, страницу CPL3, код отказа, контрольные слова и очистку ресурсов. Несовпадение любого значения завершает приёмку ошибкой.
- ABI syscall не менялся. Полномочие `display_output` осталось выданным, чтобы отказ syscall 47 проверял именно отсутствие права чтения системной статистики.

## Проверка

```powershell
python -m py_compile tools/host/build_impl.py tools/host/platform_check.py
python tools/host/build.py --platform-case surface-no-stats --out TEMP/stage418-syscall47-no-stats
python tools/host/test_boot.py --build TEMP/stage418-syscall47-no-stats --timeout 60
python tools/host/build.py --platform-case surface --out TEMP/stage418-syscall47-authorized-control
python tools/host/test_boot.py --build TEMP/stage418-syscall47-authorized-control --timeout 60
```

- Сборка и QEMU — PASS: QEMU 11.1.0, q35/TCG, 128 МиБ, 1 CPU.
- `safe04_syscall47_missing_authority`: PASS; `IPC_DENIED`, 16 слов сохранены, частичной записи нет.
- Разрешённый профиль `surface`: PASS; syscall 47 выдал 128-байтовый снимок версии 1, проверки этапов 416/417 сохранили контрольные слова.
- Один компонент создан и завершён; faults=0, активных ресурсов после завершения нет.
- Счётчик `p_reap` сообщает 16 возвращённых страниц; локальный журнал освобождений компонента — 17 операций. Это разные накопительные показатели: одна страница освобождена явным syscall до завершения, остальные вернул `p_reap`. Остаточных ресурсов не обнаружено.
- SHA-256 образа: `bac9291a5924ad88bc990293edbfea48516cd4cab3dbfbb144bd7b5f3cc7e600`.
- SHA-256 EFI: `03875f964ae815636ad1bf7116718a43020b35b0dbb7724f340ddeb7e076df8a`.
- Контрольный образ `surface`: SHA-256 `ed7a4691a46ef1cc5704053387b04ea0f156325cf5be9c94185efdefd60720f7`; EFI `95c84e970c13e797cac1151d7663eac9271b7205cd6b0aae71802a40ddd96be0`.
- Артефакты: `TEMP/stage418-syscall47-no-stats/platform-report.json`, `boot-report.json`, `build-report.json`, `guseva-p0.img`, `BOOTX64.EFI`.
- Артефакты контроля: `TEMP/stage418-syscall47-authorized-control/boot-report.json`, `platform-report.json`, `guseva-p0.img`, `BOOTX64.EFI`.

## Границы

Это адресная проверка полномочия syscall 47 в одном CPL3-компоненте на одном CPU. Она не закрывает SAFE-04, не проверяет SMP или полную регрессию K8. Снимок не запрашивался с полномочием; успешный путь syscall 47 покрыт предыдущими этапами.

Предэтапный резерв Office Git: ветка `backup/stage-snapshots`, commit `1bcd0f96bf31a54d79f320eae2b0378da9ca54bc`.

## Файлы этапа

| Файл | Назначение | Строки |
|---|---|---:|
| `src/drivers/platform_surface.gsl` | CPL3-сценарий отказа syscall 47 и проверка 16 слов | +20 / −1 |
| `src/kernel/core/platform_acceptance.gsl` | Назначение роли и точной маски полномочий профилю | +3 / −0 |
| `tools/host/build_impl.py` | Выбор профиля, пакета и полномочий при сборке | +8 / −6 |
| `tools/host/platform_check.py` | Точная проверка отказа, буфера и очистки; исключение неподтверждённого визуального утверждения | +51 / −19 |
| `docs/stages/KERNEL_STAGE_418.md` | Отчёт этапа | создан; число строк отражено в отчёте Control Center |
| `docs/reports/control-center/SAFE-04-SYSCALL47-RIGHTS-418.md` | Отчёт карточки | создан; число строк указано в конце файла |
| `docs/roadmap/KERNEL_CHECKLIST.md` | Актуальная точка и статус SAFE-04 | +1 / −1 строка |
| `docs/roadmap/KERNEL_ROADMAP.md` | Текущая точка проекта | +1 / −1 строка |
| `CHANGELOG.md` | История результата | +8 / −0 строк |

Новых модулей GSL и изменений syscall ABI нет.
