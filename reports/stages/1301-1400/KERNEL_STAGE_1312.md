# Этап 1312 — сквозная приёмка личных файлов

Из чистой установки на копии виртуального RAW создана папка PAPERS клавишей F6. Внутри по F4 создан NEW.TXT. Пустой документ открыт в отдельном CPL3-редакторе. Введено «привет», сохранено по F10. Редактор закрыт, из приложения «Файлы» выполнено переименование по F2 в MEMO.TXT.

Проверены имя и размер записи, обе копии FAT, точные 12 байтов UTF-8, очистка commit и исходное содержимое NOTES.TXT. После холодной загрузки того же RAW редактор открыл PAPERS/MEMO.TXT с тем же текстом. Первая сессия выполнила 30 операций записи, вторая — 0. RAW после второй сессии побайтово совпал с сохранённым диском.

Использован подтверждённый образ этапа 1311 `0fa5b154eef61e156b0a4f2edf063bf52196da04acc1940b3b5819232d2afb89`. PRE Office Git `350559e71a05a29daaaeb415e4e7d0f1aba5bfab`. Артефакты и сценарий прогона доступны в `TEMP/product-desktop-1311/personal-workflow-1312` и `TEMP/product-desktop-1312-workflow.py`.

Запуск из `<корень проекта>` командой `python "Guseva OS Dev Shell.pyw" --build TEMP/product-desktop-1311 --installed-disk TEMP/product-desktop-1311/personal-workflow-1312/directory.raw`. Открыть «Файлы» → PAPERS → MEMO.TXT → «Редактор».

Групповая запись при прерывании требует отдельной приёмки. Исходники и статусы технической приёмки на этом этапе не менялись.

| Файл | Строк добавлено |
|---|---:|
| docs/roadmap/PRODUCT_ROADMAP.md | 1 |
| CHANGELOG.md | 4 |
| docs/reports/control-center/PRODUCT-DESKTOP-01-1312.md | 5 |
| docs/stages/KERNEL_STAGE_1312.md | 18 |
