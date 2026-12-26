# Этап 809 — DEV-04: гостевая приёмка GSL IQT в профиле 44

**Результат:** PASS для mode 44, который действительно включает изменённую ветвь `platform_codegen.py` 40–44. Дев-04 и карточка `DEV-04-660` остаются открытыми.

## Причина повторной приёмки

Аудит Stage 808 обнаружил, что сборка `vtd-dma-gsl-pmm-teardown` использует mode 33. Этот режим не генерирует QI bridge, изменённый для mode 40–44, поэтому прежний QEMU PASS не доказывал вызов нового packet builder. Нативные тесты Stage 807/808 остаются валидными. Stage 809 закрывает именно разрыв гостевой приёмки.

## Исправление и реализация

- Перенастроена точка вставки Stage 784: она искала старый комментарий про ручные QI descriptors, удалённый Stage 807. После коррекции свежий mode 44 компилируется с сохранением mapping setup.
- Mode 44 вызывает GSL-построитель Context-cache/IOTLB/WAIT. Код берёт возвращённый GSL следующий IQT и публикует его; дальнейший Device-TLB IQT намеренно удерживается для ограниченного timeout/quarantine сценария.
- В гостевом отказе GSL domain помещён в карантин, context и IOVA mapping сохранены, reactivation отказана, teardown отсутствует, Bus Master отключён. Это специально withheld-completion test, не аппаратный ITE/timeout.

## Проверки

- `python -m py_compile src/kernel/arch/x86_64/platform_codegen.py tests/kernel/test_platform.py` — PASS.
- `python -m unittest tests.kernel.test_platform.PlatformTests.test_dma_domain_lifecycle -v` — PASS.
- `python tools/host/build.py --iommu-test vtd-context-gsl-device-tlb-active-timeout --out work/stage809-iqt-mode44` — PASS, mode 44.
- `python tools/host/qemu_acceptance.py --build work/stage809-iqt-mode44 --iommu-profile intel --timeout 90` — PASS, headless QEMU 11.1 q35/TCG, 128 MiB, 1 CPU. Специализированный отчёт классифицирует результат как `PASS_TEST_ONLY_WITHHELD_COMPLETION`: Context-cache `0x11`, IOTLB `0x12`, WAIT `0x25`; IQH=IQT=`0x30`, token `0x51490001` завершён. Следующий WAIT не опубликован, bounded guest poll истёк; домен карантинирован, teardown не выполнялся, context/mapping сохранены.
- Образ `work/stage809-iqt-mode44/guseva-p0.img`: 17 825 792 байта, SHA-256 `0bb975ca891ef53919da1beec7264f8eaf95d3635738596508624e7c794b113a`. EFI: 2 185 216 байт, SHA-256 `1b239e10a330beaff6b12b0b1acaaee3581c702f417bbd81a662308bbab73948`.

## Границы

Результат доказывает QEMU-вызов GSL builder и использование возвращённого IQT в одном test-only профиле. Он не доказывает реальный VT-d ITE/timeout, физическую DMA/NIC, production QI service или полную K8-регрессию. DEV-04 остаётся частичным. Графика и Dev Shell не запускались; screen artifacts не просматривались.

## Файлы и артефакты

- Изменения от snapshot `9b34b6bc546d8ea07189bb3ac81f0d1dab5f34f3`: `src/kernel/arch/x86_64/platform_codegen.py` +1/−1; `KERNEL_CHECKLIST.md` +5/−3; `KERNEL_ROADMAP.md` +1/−1; `CHANGELOG.md` +9/−2. Отчёты 807/808 дополнены caveat по mode 33; их текущий размер: 41/11 и 36/11 строк.
- Созданы `docs/stages/KERNEL_STAGE_809.md` (31 строка), `docs/reports/control-center/DEV-04-QI-GUEST-ACCEPTANCE-809.md` (10 строк), `work/stage809-iqt-mode44/stage809-artifact-inventory.md` (108 строк; перечисляет 102 файла сборки/приёмки).
- Все текстовые line counts и размеры двоичных результатов указаны в inventory; основные образы и их размеры/SHA приведены выше. SQLite Control Center обновлён записью этапа; offline export перегенерирован.
