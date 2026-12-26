# Этап 948 — SAFE-09: общий BLK/ATA маршрут, ёмкость и отказ IDENTIFY

**Результат: ограниченный PASS на UP/QEMU, три профиля одной приёмочной матрицы. SAFE-09 остаётся открытым.**

## Что исправлено

- Штатный `blk-route` реально завершал client → CPL3 block service → CPL3 ATA driver, но kernel validator ошибочно требовал отказ `failed=19/progress=0` и не принимал нормальный `COMPLETED=5`. Проверка mode 79 теперь принимает обычный успех и оставляет отдельные проверки отказных режимов.
- Профиль `ata-identify-unsupported` был объявлен в сборщике и QEMU, но ядро не настраивало для него роль ATA-драйвера, устройства и полномочия. Режим 80 подключён к уже существующей конфигурации ATA PIO.
- Ожидаемый ATA `ABRT` сохраняется для диагностики по смещению `data+520`, а поле ошибки компонента очищается перед штатным завершением. Гостевой снимок подтверждает `data+32=0`, результат профиля `data+512=5`, ATA-ошибку `data+520=14`.
- Host acceptance включает профиль отказа в учёт динамических выделений и пропускает только неприменимые для него проверки старого frozen validator; профиль проверяется отдельными фактическими критериями QEMU/guest/QMP.
- Драйвер выполняет `IDENTIFY DEVICE` перед READ, проверяет поддержку LBA, геометрию, размер сектора и диапазон `LBA + count` относительно ёмкости ответа устройства. Для QEMU fixture фактическая ёмкость — 2048 секторов, сектор — 512 байт.

## Матрица приёмки

| Профиль | Гостевой результат | QEMU/QMP | Результат |
|---|---|---|---|
| `blk-route`, LBA 2/count 8 | `BLK_ROUTE_PASS`, клиент `COMPLETED`, 3 CPL3-компонента, faults=0, освобождено 60 страниц | 8 чтений / 4096 B; записей 0; SHA fixture до/после `4a6104adfcb0a033a312775179b2e5d8a8d599a3c1acf4e1e6cabdfcc370594f` | PASS |
| `blk-route`, LBA 2046/count 2 | `BLK_ROUTE_EXACT_CAPACITY_PASS`, QEMU capacity=2048, 3 компонента, faults=0 | 2 чтения / 1024 B; записей 0; SHA fixture не изменился | PASS |
| `ata-identify-unsupported` (QEMU IDE CD) | `valid=0`, capacity=0, sector=512; `ATA_IDENTIFY_REJECT_PASS`; компонент завершился без fault, остаточных полномочий/запросов/leases нет; освобождено 24 страницы | чтений и записей 0; SHA fixture не изменился | PASS |

Все три свежие сборки и headless QEMU-приёмки завершились PASS на QEMU 11.1.0, q35/TCG, UEFI, 128 MiB, 1 CPU. Образы и boot-report привязаны к SHA-256:

- штатный BLK route: `5e1e63793edabeb21c9b0f6821e378766ec07544cd94bbbc09102f1b7cf7512b`;
- граница ёмкости: `8ad1bb1ca4f1ce11257fcd6c7dd7900552b6169d4a45beb281b08d0a99bd148c`;
- отказ IDENTIFY: `875d0f809d52148e8b9ae43cc81add46bba1e4359f62943692233ed44ad012c0`.

## Воспроизведение

Из корня проекта:

```powershell
python tools/host/build.py --platform-case blk-route --out TEMP/stage948-blk-matrix/route-final
python tools/host/qemu_acceptance.py --build TEMP/stage948-blk-matrix/route-final --timeout 60
python tools/host/build.py --platform-case blk-route --blk-request-lba 2046 --blk-request-count 2 --blk-exact-capacity-test --out TEMP/stage948-blk-matrix/capacity-boundary-final
python tools/host/qemu_acceptance.py --build TEMP/stage948-blk-matrix/capacity-boundary-final --timeout 60
python tools/host/build.py --platform-case ata-identify-unsupported --out TEMP/stage948-blk-matrix/identify-reject-final
python tools/host/qemu_acceptance.py --build TEMP/stage948-blk-matrix/identify-reject-final --timeout 60
```

Артефакты каждого профиля находятся в одноимённых каталогах `TEMP/stage948-blk-matrix`: `build-report.json`, `boot-report.json`, `boot.log`, `platform-state.bin`, guest page snapshots, EFI и диск-образ. QEMU-отчёты и команды также сохранены в `work/stage948-*-final.log`.

## Границы

Это один функциональный этап с матрицей из трёх профилей, а не три отдельных этапа. Он не закрывает SAFE-09: файловая служба/FS-01 и её handles/права, обновление и доверие к пакетам, долговременная атомарная запись/rollback и полная K8 остаются отдельными незавершёнными критериями. BLK-служба сохраняет консервативный статический предел 2048 секторов; гостевой ATA-драйвер дополнительно сверяет каждый диапазон с текущим IDENTIFY-ответом. Проверены только QEMU fixture, не физический накопитель; запись и FLUSH в этой матрице отсутствуют.

## Файлы этапа

| Файл | Назначение и изменение |
|---|---|
| `src/kernel/core/platform_acceptance.gsl` | Исправлена проверка штатного BLK результата и подключён mode 80; относительно предэтапного snapshot: +9/−7 строк. |
| `src/drivers/platform_device.gsl` | Ошибка ожидаемого IDENTIFY отказа сохраняется отдельно, компонент завершается штатно; +1/−1 строка. |
| `tools/host/platform_check.py` | Явная проверка штатного BLK маршрута и включение отказного профиля в соответствующие проверки; +54/−3 строки. |
| `tools/host/qemu_acceptance.py` | Учёт runtime allocations профиля отказного IDENTIFY; +1/−1 строка. |
| `docs/stages/KERNEL_STAGE_948.md` | Этот технический отчёт; 60 строк. |
| `docs/reports/control-center/SAFE-09-BLK-IDENTIFY-948.md` | Карточка результата и ссылки на доказательства; 26 строк до итоговой правки. |
| `CHANGELOG.md` | Запись о реализации, проверках и ограничениях; добавлено 6 строк. |
| `docs/roadmap/KERNEL_ROADMAP.md` | Обновлена проверенная точка, предыдущие контрольные точки и пределы SAFE-09; добавлено 3 строки и заменены 3. |
| `docs/roadmap/KERNEL_CHECKLIST.md` | Добавлена запись этапа 948; SAFE-09 намеренно остаётся частичным; добавлены 2 строки. |

Предэтапный Office Git snapshot: `c4f54155c9735215cc6189cd7529eccfa1858cce`. Номер следующего этапа не означает принятие родительского пункта SAFE-09.