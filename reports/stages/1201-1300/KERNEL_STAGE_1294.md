# Этап 1294 — USER в установленной виртуальной станции

Добавлен запуск подготовленного установщиком RAW через Dev Shell. Он проверяет области EFI и BOOT.MAN по сборке Observer и подключает RAW как загрузочный диск primary master. Пользовательский раздел не переписывается при запуске. Режим отдельного диска из этапа 1293 сохранён.

Штатный установщик прошёл сценарий clean. Observer подтвердил USER на LBA 133120–264191. Затем два запуска Dev Shell с PID 22832 и 32332 подтвердили готовность контроллера и контекст USER у рабочего стола 65540, faults=0. SHA-256 RAW до и после двух загрузок совпал: `a4469a01b0e988651b7c0000e0fc4af7e9813fa8b8f48e38d3ca71d0feded14a`. Прошли 19 тестов Dev Shell.

Первый наблюдательный прогон ждал точную строку INPUT:READY и завершился по сроку при подтверждённой привязке EFI. Повтор проверил данные диспетчера и полученный рабочим столом контекст. Журналы всех загрузок сохранены. Запись пользовательского документа и обновление установленной сборки с сохранением USER отдельно не подтверждались.

Предварительный снимок Office `c9913b1039ed297fc383577bf7272ca274e8b8a0`. Машинные отчёты: `TEMP/installer/stage1294-station/result.json` и `TEMP/product-desktop-1294/installed-station-restart.json`.

Запуск из корня: `python "Guseva OS Dev Shell.pyw" --build TEMP/product-desktop-1294 --installed-disk TEMP/installer/stage1294-station/target.raw`.

| Файл | Строки |
|---|---|
| `tools/host/dev_shell.py` | +51/−14 |
| `docs/structure/DEV_SHELL.md`, `docs/roadmap/PRODUCT_ROADMAP.md`, `CHANGELOG.md` | +2/−0, +1/−0, +4/−0 |
| `docs/stages/KERNEL_STAGE_1294.md` | Новый, 18 строк |
| `docs/reports/control-center/PRODUCT-DESKTOP-01-1294.md` | Новый, 5 строк |
