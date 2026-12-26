# Этап 419 — SAFE-04: syscall 49 без display_output

Статус: адресная CPL3/QEMU-приёмка пройдена; этап передан на проверку. SAFE-04 остаётся открытым.

## Цель

Подтвердить, что syscall 49 отказывает компоненту без `display_output`, даже если он передаёт корректный пользовательский описатель и буфер пикселей.

## Реализация и результат

- Добавлен профиль сборки `surface-no-display` и выделен режим 63 для того же CPL3-драйвера поверхности с нулевой маской полномочий.
- Компонент подготовил корректный описатель 2×2 и два контрольных пиксельных слова в своей отображённой User-странице, затем вызвал syscall 49.
- QEMU подтвердил `IPC_DENIED`; описатель и пиксели сохранились, код ошибки компонента остался нулевым, повторный syscall 19 вернул прежний ID, контрольный маркер установлен.
- Исходный путь syscall 49 сначала проверяет `display_output`; без него чтение описателя и пикселей и вызовы GOP недостижимы. Прямое сравнение framebuffer до/после в этом профиле не выполнялось.
- Компонент штатно завершился: 14 страниц возвращено и совпало с локальным журналом освобождения, faults=0, остаточных ресурсов нет.
- ABI и поведение разрешённого профиля не менялись.

## Проверка

```powershell
python -m py_compile tools/host/build_impl.py tools/host/platform_check.py
python tools/host/build.py --platform-case surface-no-display --out TEMP/stage419-syscall49-no-display
python tools/host/test_boot.py --build TEMP/stage419-syscall49-no-display --timeout 60
python tools/host/build.py --platform-case surface --out TEMP/stage419-surface-authorized-control
python tools/host/test_boot.py --build TEMP/stage419-surface-authorized-control --timeout 60
python tools/host/build.py --platform-case surface-no-stats --out TEMP/stage419-syscall47-regression
python tools/host/test_boot.py --build TEMP/stage419-syscall47-regression --timeout 60
```

- Все три свежих QEMU-запуска — PASS на QEMU 11.1.0, q35/TCG, 128 МиБ, 1 CPU.
- `surface-no-display`: `IPC_DENIED`, валидный буфер и описатель сохранены, компонент продолжил работу, 14/14 страниц очищены, faults=0.
- Разрешённый `surface`: PASS; контрольный вызов syscall 49 и проверки syscall 47 из этапов 416/417 прошли.
- `surface-no-stats`: PASS; предшествующая проверка полномочия syscall 47 из этапа 418 сохранила поведение.
- Образ основного профиля SHA-256 `712b24e9f6d50d9c57e40e86a142be9210a5d57fd9a5c55ff4d316db47adfde7`; EFI `9b8b550bdfc02d2c21f9e4e3934ae9e526e9e751ead3ad28fcafee3e2311c3b1`.
- Разрешённый контрольный образ SHA-256 `3f82c6c9b9785199423a43029d455a97e3ce0d6a00c88cb082780c3c3158a639`; EFI `dc7eecfe287598e837010a455daebc6aef7c44d912d702fd1134ca8a13d00693`.
- Регрессия `surface-no-stats`: образ `e45210dfbf40b57112ec721f73c99a0b2aa09e3361a2c9df96f712f4ca663210`; EFI `27eb4e6a953c6f9fcbf46cd4f87fb921c605e4d1155eb9de0159816cccc51183`.
- Все три дисковых образа — 17 825 792 байта; EFI: 1 134 592, 1 157 632 и 1 134 592 байта соответственно.
- Предэтапный резерв Office Git: `fff14684b664584d4fc4fa56ea3faa505febcbf5`, ветка `backup/stage-snapshots`.

## Границы

Это адресная проверка одного полномочия в одном CPL3-компоненте на одном CPU. Она не закрывает SAFE-04, не заменяет K8-регрессию и не проверяет SMP или реальный GOP на оборудовании. Неизменность framebuffer следует из проверенного порядка ветвления syscall; отдельного снимка экрана до/после нет.

## Файлы этапа

| Файл | Назначение | Строки |
|---|---|---:|
| `src/drivers/platform_surface.gsl` | CPL3-вызов syscall 49 без полномочия с валидным буфером | +17 / −0 |
| `src/kernel/core/platform_acceptance.gsl` | режим 63, роль и нулевая маска полномочий | +3 / −0 |
| `tools/host/build_impl.py` | профиль `surface-no-display`, выбор GSL-пакета и данных | +7 / −7 |
| `tools/host/platform_check.py` | проверка отказа, сохранности данных и очистки ресурсов | +34 / −3 |
| `docs/stages/KERNEL_STAGE_419.md` | этот отчёт этапа | создан; 58 строк |
| `docs/reports/control-center/SAFE-04-SYSCALL49-NO-DISPLAY-419.md` | карточка Control Center | создан; 40 строк |
| `docs/roadmap/KERNEL_CHECKLIST.md` | текущая точка и история SAFE-04 | +2 / −1 |
| `docs/roadmap/KERNEL_ROADMAP.md` | текущая точка проекта | +1 / −1 |
| `CHANGELOG.md` | запись результата | +8 / −0 |

Артефакты: `TEMP/stage419-syscall49-no-display/`, `TEMP/stage419-surface-authorized-control/`, `TEMP/stage419-syscall47-regression/`.
