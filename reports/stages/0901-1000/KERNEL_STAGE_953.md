# Этап 953 — SAFE-09 / FS-01: сканирование корневого каталога по 8.3 имени

**Результат:** PASS для ограниченного UP/QEMU профиля.

## Реализовано

- Фиксированная проверка единственной записи заменена поиском по переданному 8.3 имени в 16 записях одного корневого сектора.
- Поиск пропускает удалённую запись и проверяет атрибуты, чтобы не принять LFN, метку тома или каталог за обычный файл.
- QEMU fixture содержит посторонний файл в позиции 0, удалённую запись в позиции 1 и `HELLO.TXT` в позиции 2. CPL3-клиент нашёл именно третью запись, затем подтвердил FAT EOC и 16 байт файла по прежнему CPL3 BLK/ATA маршруту.
- QEMU/QMP: 4 чтения / 2048 байт, 0 записей, fixture hash unchanged (`24dbf817ad0ca9452f5769390569e328c6931f790090facf6e973b8ceb80a682`); 3 компонента, faults=0, 79 страниц возвращено. EFI image SHA-256 `90c709d8a7686ceb4ab6b06d2cf32fa714cbc1f10847a7a741419ee820df932d`.

## Границы

Поиск ограничен одним сектором корневого каталога и именем 8.3. Нет подкаталогов, LFN, нескольких секторов/кластеров файла, общего результата метаданных или отказной матрицы недопустимых цепочек. Запись/FLUSH, восстановление, физический носитель и полная K8 не проверялись. FS-01 и SAFE-09 остаются открытыми.

## Изменённые файлы

- `src/services/fat32_том_только_чтение.gsl` — поиск 8.3 имени с ограниченным сканированием каталога.
- `src/apps/blk01_клиент_маршрута.gsl` — клиент использует поиск и проверяет позицию найденной записи.
- `tools/host/qemu_acceptance.py` — fixture с отвлекающей и удалённой записями перед целевой.
- Документация: FS-01 contract, checklist, roadmap, CHANGELOG и отчёты этапа/Control Center.

## Воспроизведение

```powershell
python tools/host/build.py --out TEMP/stage953-fat32-directory-scan --platform-case blk-route --blk-fixture-sectors 66581 --blk-request-lba 0 --blk-request-count 1 --blk-repeat-requests 4
python tools/host/qemu_acceptance.py --build TEMP/stage953-fat32-directory-scan --timeout 60
```

Свидетельства: `TEMP/stage953-fat32-directory-scan/build-report.json`, `boot-report.json`, `boot.log`. Предэтапный Git snapshot: `74faa1d05e49a8690c362b96f8e81a23a4fc19ef` (`backup/stage-snapshots`). Продолжать в карточке SAFE-09-FS01-950.
