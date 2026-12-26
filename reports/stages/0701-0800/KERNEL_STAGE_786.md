# Этап 786 — DEV-04: синтетический ITE после публикации Device-TLB

Дата: 28 ноября 2026 года  
Предэтапный Office Git snapshot: `77974ba94bc95994e0c23a0fa1794c465a389fc1`  
Control Center: `DEV-04-786`  
Результат: целевая Native-проверка и Intel q35/TCG QEMU acceptance PASS; DEV-04 остаётся частичным.

## Цель

Проверить fail-closed при синтетическом ITE, возникшем после публикации Device-TLB descriptor и WAIT. Ожидалось, что GSL-домен будет помещён в карантин, повторная активация и повторная сериализация будут отклонены, выходной буфер останется неизменным, а контекст и mapping не будут освобождены.

## Что изменено

- Добавлен отдельный профиль `vtd-context-gsl-device-tlb-active-ite-postpub` (режим 42). В отличие от этапа 785, он сначала публикует Device-TLB descriptor и WAIT, затем перед гостевым циклом опроса вводит ITE только в тестовый override, не записывая аппаратный FSTS.
- После инъекции домен карантинируется. Профиль проверяет отказ повторной активации и сериализатора при неизменности 16-байтного выходного буфера. Teardown намеренно не запускается.
- Расширены build/codegen/QEMU acceptance. В ходе первой загрузки обнаружен и исправлен пропуск UEFI bridge: список профилей, для которых передаются адреса VT-d root/context tables в ядро, заканчивался режимом 41; режим 42 получал нулевые указатели.

## Проверки

- Свежая сборка: `python tools/host/build.py --out TEMP/stage786-vtd-device-tlb-postpub-ite --iommu-test vtd-context-gsl-device-tlb-active-ite-postpub --platform-case рабочий-стол` — PASS. EFI: 2 179 072 байта; SHA-256 `63fc95aafbe8d878ad3d41349aa465dbd81a258d9c3e3aba07a052629b0a324d`.
- Intel q35/TCG QEMU acceptance: `python tools/host/qemu_acceptance.py --build TEMP/stage786-vtd-device-tlb-postpub-ite --iommu-profile intel --timeout 90` — PASS; QEMU version not recorded (old qemu=16 was VT-d VER=0x10), 128 МиБ, один CPU. QEMU выполнил опубликованный WAIT до начала гостевого опроса; следовательно это проверка обработки synthetic guard после публикации, но не зависший аппаратный WAIT.
- Соседний режим Stage 784 (mode 40) повторно собран из текущего исходника и прошёл Intel q35/TCG QEMU acceptance PASS: EFI 2 178 560 байт, SHA-256 `bcd5efedee5b349c1bd2e90840d8ce2cae5577a09f61b6f7c6c6859862e69681`; образ SHA-256 `d8f80ab3c4b9d954a154ca2ec34f3d222e48b54a38a3b99151111af698b91fe8`.
- Native focused: `GUSEVA_PLATFORM_DMA_MULTI_REQUESTER_ONLY=1 python -m unittest discover -s tests/kernel -p test_platform.py -k common_objects_and_devices -v` — 1/1 PASS.
- QMP snapshot и trace подтвердили descriptor Device-TLB, следующий WAIT, completion `0x51490002`, head/tail `80/80`, сохранённые контекст и три PTE, реальный FSTS `0`, включённые TE/QI и выключенный PCI Bus Master.

## Границы результата

QEMU не смоделировал аппаратный Device-TLB timeout/ITE; synthetic status не записывался в FSTS. PCI Bus Master оставался выключенным, реальная DMA/NIC не выполнялась. Это не закрывает DEV-04, аппаратную приёмку, полную K8-регрессию или проверку на отдельном ПК.

## Артефакты

Сводка с размерами и SHA-256: `TEMP/stage786-vtd-device-tlb-postpub-ite/stage786-artifact-inventory.md` (материал в рабочем архиве). Полный acceptance JSON, boot log, QI trace и бинарные QMP snapshots находятся в том же каталоге сборки.
