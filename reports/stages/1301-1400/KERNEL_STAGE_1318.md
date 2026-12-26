# Этап 1318 — восстановление загрузки виртуальной станции

Команда Dev Shell `--restore-boot-copy` проверяет обе GPT, разметку чистой установки и служебные записи прежнего ESP. Создаёт отдельный RAW и собирает ESP текущей сборки с привязкой к тем же разделам. Сверяет контрольным чтением области за пределами ESP и публикует только готовую копию. Существующий выходной файл отклоняется.

На копии RAW с DOCS/NEW.TXT обнулён сектор первого кластера BOOTX64.EFI. Обычная проверка запуска отклонила повреждённый образ. Команда создала восстановленную копию. GPT и области за пределами ESP совпали с исходными побайтово. QEMU через штатный Dev Shell загрузился и открыл DOCS/NEW.TXT. Точные 12 байтов UTF-8 «привет» проверены на USER. Хеш исходной повреждённой копии после испытания совпал с хешем до запуска.

Первые попытки с исторической сборкой прошли копирование, но Dev Shell отказал в запуске по действующей проверке актуальности. После пересборки на текущих исходниках загрузка прошла. Гостевой образ имеет SHA-256 `7dd1ae429ba4ae2d0af341f113a63eaf19bdb969b363371c3065e0f9f5cff9e5`, подтверждение Office PRE `9c05dc03dc69698ff8666260ecc8330c2d8a588d`. Прошли 19 тестов Dev Shell. Машинный отчёт `TEMP/product-desktop-1318/result.json`.

Из `<корень проекта>` выполнить `python "Guseva OS Dev Shell.pyw" --build TEMP/product-desktop-1318 --installed-disk TEMP/product-desktop-1318/station.raw`. Открыть «Файлы» → DOCS → NEW.TXT → «Редактор». Для создания ещё одной копии из остановленной станции использовать `--installed-disk TEMP/product-desktop-1318/damaged.raw --previous-build TEMP/product-desktop-1317 --build TEMP/product-desktop-1318 --restore-boot-copy TEMP/product-desktop-1318/another.raw`.

Поддерживается RAW чистой установки с целыми GPT и служебными записями ESP. Физические накопители, соседство с другой ОС и смена версии формата USER вне этого прогона.

| Файл | Строк всего | Добавлено / удалено |
|---|---:|---:|
| tools/host/dev_shell.py | 3972 | 14 / 6 |
| tools/host/installer_image.py | 104 | 8 / 0 |
| tools/host/station_disk_recovery.py | 144 | 144 / 0 |
| docs/structure/DEV_SHELL.md | 48 | 4 / 0 |
| docs/roadmap/PRODUCT_ROADMAP.md | 67 | 2 / 0 |
| CHANGELOG.md | 15062 | 4 / 0 |
| docs/reports/control-center/PRODUCT-DESKTOP-01-1318.md | 5 | 5 / 0 |
| docs/stages/KERNEL_STAGE_1318.md | 22 | 22 / 0 |
