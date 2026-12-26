# Этап 785 — DEV-04: отказ ITE после активации GSL DMA-домена

Дата: 28 ноября 2026 года  
Предэтапный Office Git snapshot: `e382967d30d6ab2e87299845bb33e90f268241ed`  
Control Center: `DEV-04-785`  
Результат: свежая сборка, целевая Native-проверка и Intel q35/TCG QEMU-приёмка PASS; DEV-04 остаётся частичным.

## Цель

Проверить безопасный отказ после активации GSL requester с непустым IOVA mapping: карантин домена, запрет повторной активации и запрет выпуска Device-TLB descriptor, сохраняя контекст и отображение. QEMU не моделирует реальный аппаратный Device-TLB timeout, поэтому ITE вводится явно тестовым профилем и не записывается в аппаратный FSTS.

## Что изменено

- Добавлен тестовый профиль `vtd-context-gsl-device-tlb-active-ite` (режим 41) с отдельным флагом синтетического ITE. Запросчик `01:00.0` получает GSL-контекст и read-only отображение `IOVA 0x07000000`; Bus Master остаётся выключенным.
- Перед командами Device-TLB отображённый GSL-домен теперь явно переводится из зарегистрированного состояния в активное — после публикации контекста/IOVA и завершения начальной context-cache/IOTLB-инвалидации. Та же последовательность действует для профиля Stage 784.
- `dma_device_tlb_описатель_построить` теперь допускает только статус домена `активен` (2). Зарегистрированный и карантинный домены не могут выпускать аппаратный descriptor; при отказе выходной буфер не изменяется.
- Native multi-requester сценарий проверяет обе стороны правила: активный домен строит ожидаемый descriptor; после карантина тот же запрос отклоняется без изменения sentinel.
- QEMU acceptance проверяет карантин, отказ реактивации и сериализатора, сохранение активного контекста/трёх PTE, неизменённый QI ring и completion, `TE=1`/`QIES=1`, реальный `FSTS=0`, выключенный Bus Master и отсутствие Device-TLB descriptor в trace.

## Проверки и результаты

- Целевая Native-проверка: `GUSEVA_PLATFORM_DMA_MULTI_REQUESTER_ONLY=1 python -m unittest discover -s tests/kernel -p test_platform.py -k common_objects_and_devices -v` — **1/1 PASS**. Первый прогон после ужесточения обнаружил устаревшее ожидание теста: он создавал descriptor уже после карантина. Тест переставлен так, чтобы проверять штатную публикацию до карантина и безопасный отказ после него; повторный прогон прошёл.
- Свежая сборка режима 41: `python tools/host/build.py --out TEMP/stage785-vtd-gsl-device-tlb-ite --iommu-test vtd-context-gsl-device-tlb-active-ite --platform-case рабочий-стол` — PASS; EFI 2 179 072 байта, SHA-256 `d3fcd7a5e47f732e2beb6a66e027eca012a9ce505869b6af5a1ebe28be0a13a8`.
- Intel VT-d QEMU acceptance режима 41: `python tools/host/qemu_acceptance.py --build TEMP/stage785-vtd-gsl-device-tlb-ite --iommu-profile intel --timeout 90` — **PASS**, QEMU version not recorded (old qemu=16 was VT-d VER=0x10), q35/TCG, 128 МиБ, 1 CPU; образ SHA-256 `5c5d09e56dd8018b38cc884c4d30ade28477f74790dae5cff460da26285b5dfc`.
- Свежая регрессия режима 40 (`vtd-context-gsl-device-tlb-active-map`) после требования активного статуса — **PASS** на тех же параметрах QEMU. Она подтвердила, что корректно активированный mapping по-прежнему проходит Device-TLB invalidation/WAIT.
- Отчёт гостя: `PASS_SYNTHETIC_GUEST_GUARD`; quarantined domain=true, повторная активация отказана, descriptor не опубликован, mapping/context сохранены, реальный `FSTS=0`, Bus Master=false. QI завершён до инъекции: `IQH=IQT=48`, WAIT token `0x51490001`; после guard не добавлялись дескрипторы.
- В семи затронутых исходниках новых хвостовых пробелов нет. Общий `git diff --check` дополнительно сообщает о двух пробелах в `src/kernel/core/platform_runtime.gsl` (строки 3297 и 3299), не относящихся к Stage 785.

## Границы результата

Это проверка тестовой отказной ветви на активном GSL mapping, а не измерение аппаратного timeout/ITE. Реальный `FSTS.ITE` не устанавливался; PCI Bus Master и реальная DMA не включались; физический ATS/NIC, SMP и полная K8-регрессия не проверялись. DEV-04 остаётся частичным.

## Файлы и артефакты

Изменения исходников относительно предэтапного снимка: `tools/host/build_impl.py` (+3/−2 строки), `src/boot/uefi/x86_64/uefi_entry.S` (+2/−2), `src/kernel/arch/x86_64/platform_codegen.py` (+153/−15), `tools/host/qemu_acceptance.py` (+158/−86), `src/kernel/core/kernel.gsl` (+7/−7), `src/kernel/core/platform_dma.gsl` (+3/−1), `tests/kernel/test_platform.py` (+4/−1). Подсчёт сравнивает содержимое файлов с snapshot `e382967d…`; строка в отчёте включает и Stage 785 test-profile plumbing, уже внесённый в ходе этапа.

Созданные документы: `docs/stages/KERNEL_STAGE_785.md` — 41 строка; `docs/reports/control-center/DEV-04-ITE-TIMEOUT-785.md` — 18 строк; `TEMP/stage785-vtd-gsl-device-tlb-ite/stage785-artifact-inventory.md` — 21 строка. Изменено: `CHANGELOG.md` (+6 строк; 4 993 строки), `docs/roadmap/KERNEL_ROADMAP.md` (+1/−1; 203 строки), `docs/roadmap/KERNEL_CHECKLIST.md` (+2/−1; 963 строки). Автономная копия Control Center обновлена: `work/control-center/offline-data.js` — 1 строка с сериализованным состоянием.

- Инвентарь Stage 785 и контрольные суммы (материал в рабочем архиве) — размер и назначение сборки, гостевых логов, QMP-снимков и trace.
- Сводка для Control Center (материал в рабочем архиве).

