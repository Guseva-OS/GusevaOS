# Этап 876 — DEV-04: отказ recovery при неподдерживаемой версии DMA registry

**Дата:** 30 ноября 2026 года  
**Результат:** PASS в свежем Intel q35/TCG QEMU профиле; DEV-04-660 остаётся в работе.

## Предэтапный Office snapshot

`0abaf4ef013db3d7334f5ef1a23147835e58445c` (`office/backup/stage-snapshots`), отправлен до изменений этапа 876.

## Проверка

В профиль `vtd-dma-edu-owner-pin-finalize-qi-iqe` добавлена попытка recovery при `version=0` в DMA registry. Гость сохраняет исходную версию, устанавливает недопустимое значение, вызывает recovery, затем восстанавливает и читает версию обратно. Acceptance сравнивает runtime latch, IQE/FSTS, IQH/IQT, descriptor, WAIT и completion до и после отказа. Recovery с действительным owner запускается только при полном совпадении состояния и восстановленной версии 1.

Host acceptance PASS. Отчёт подтвердил refusal и сохранность состояния для foreign owner, stale generation, invalid signature и invalid version. Version/signature восстановлены до retry; действительный owner завершил repair и WAIT, FSTS=0, completion=1, pin/domain освобождены после WAIT. Filter-dump содержит один ожидаемый 60-байтовый Ethernet-кадр.

Сборка SUCCESS: EFI 1 696 256 байт, SHA-256 `76a68ed23ccb427101c307ea532fe58f18cc278d6b04422678a1851c8019ed80`; образ 17 825 792 байта, SHA-256 `9600d617fe7d92a7b16e1b380291f36af4b48ebd719fc8f95f4a6b32c3f16444`. `python -m py_compile tools/host/qemu_acceptance.py` — PASS.

## Границы

Проверена одна версия registry в одном UP Intel q35/TCG сценарии. Ёмкость/число слотов, BDF и owner status остаются открытыми отрицательными вариантами. Полная K8 после тестовых изменений не запускалась; физические NIC/IOMMU и SMP не проверялись. DEV-04 открыт.

## Файлы этапа

| Файл | Назначение | Изменение / размер |
|---|---|---:|
| `src/kernel/core/platform_dma.gsl` | Отказ invalid version, проверка отсутствия мутаций и восстановление тестовой версии | +34 / −2 строки; 4 518 строк |
| `tools/host/qemu_acceptance.py` | Обязательные version markers и JSON evidence | +6 / −0 строк; 6 679 строк |
| `docs/stages/KERNEL_STAGE_876.md` | Этот отчёт | 39 строк |
| `docs/reports/control-center/DEV-04-QI-REGISTRY-VERSION-876.md` | Краткий отчёт карточки | 11 строк |
| `TEMP/stage876-bad-version/build.log` | Журнал сборки | 243 строки |
| `TEMP/stage876-bad-version/qemu-acceptance.log` | Итоговая host acceptance | 880 строк; SHA-256 `88dc16176ef4c269708457aa683a56323283b17f5d7adeacd5fb2d8057b1c0be` |
| `TEMP/stage876-bad-version/build/build-report.json` | Fingerprint сборки | 243 строки |
| `TEMP/stage876-bad-version/build/platform-report.json` | Сводные гостевые результаты | 167 строк; SHA-256 `dc20e5606273f261785061a0b914679ddf45547236d6146ff81812a67298bd01` |
| `TEMP/stage876-bad-version/build/iommu-discovery-intel-boot.log` | UART загрузки и теста | 426 строк; SHA-256 `dad9c818f8b9fea42d0715811c9706113f1c11c10b70cd9bc51caa23dee9bba0` |
| `TEMP/stage876-bad-version/build/e1000-tx.pcap` | Независимый сетевой захват | 100 байт, один кадр 60 байт |
| `CHANGELOG.md` | История этапа | обновлён |
| `docs/roadmap/KERNEL_CHECKLIST.md` | Этап 876; DEV-04 остаётся открытым | обновлён |
| `docs/roadmap/KERNEL_ROADMAP.md` | Текущая точка этапа | обновлён |
| `work/control-center/offline-data.js`, `offline-state.js` | Автономные данные Control Center | по 1 строке, генерация обновлена |