# Этап 689 — DEV-04: карантин активного GSL DMA-домена при QI IQE

**Статус: PASS в целевом QEMU отказном профиле. DEV-04 остаётся частично реализованным.**

## Цель

Проверить поведение уже активированного GSL requester domain, если следующая queued invalidation завершается VT-d IQE до второго WAIT: домен должен перейти в карантин, его context entry должна сохраниться, а выдача аппаратного ID — быть запрещена.

## Реализация и результат

- Добавлен test-only профиль `vtd-context-gsl-active-iqe` (режим 30). Он сначала подтверждает context-cache/IOTLB invalidation с WAIT, затем активирует GSL descriptor для EDU `00:04.0`.
- Следующая очередь содержит context-cache descriptor, IOTLB descriptor с зарезервированной granularity `0x800` и WAIT token 2. QEMU завершил старый WAIT token 1, отверг второй IOTLB descriptor, установил IQE; второй WAIT не исполнялся.
- GSL перевёл descriptor из active в quarantine. `dma_домен_разрешить_аппаратный_id` для этого quarantined descriptor вернул отказ. Detach/release не выполнялись; context entry и таблица сохранены.
- QMP подтвердил GSL header `(signature=1196772180, version=1, slots=255, active=0, next_domain=2, created=1, quarantined=1, released=0)` и запись домена `(generation=1, domain=1, owner=1196772180, requester=32, status=3, context, root, page-root|AW=1)`.
- Состояние VT-d: `GSTS=0x44000000` (TE=0, QIES=1), `IQH=64`, `IQT=96`, `FSTS=0x10`. PCI Bus Master не включался. QEMU trace подтверждает завершённый первый WAIT, повторное чтение ранее выполненного WAIT после включения QI, IQE на втором IOTLB descriptor и отсутствие второго WAIT.

## Проверки

- Предэтапный Office Git snapshot: `c3626066086b96ca82d575849fea88d663ee8296`, родитель `bcceb5cfdfb8dd92c01de4aab5f3878201271812`.
- `python -m py_compile tools/host/build_impl.py tools/host/qemu_acceptance.py src/kernel/arch/x86_64/platform_codegen.py` — PASS.
- `python tools/host/build.py --iommu-test vtd-context-gsl-active-iqe --out TEMP/stage689-vtd-context-gsl-active-iqe` — PASS; EFI 1 978 368 байт, SHA-256 `6cb36c2cdb4fefd96328f6cfd8b95876bd8af8d5ddbbdc4e00ab0f9e76f90978`.
- `python tools/host/qemu_acceptance.py --build TEMP/stage689-vtd-context-gsl-active-iqe --iommu-profile intel --timeout 65` — PASS, QEMU version not recorded (old qemu=16 was VT-d VER=0x10), q35/TCG, 128 МиБ, 1 CPU. Обычная загрузка рабочего стола, ввод мыши и передача/исполнение UART пакета также прошли; код приложения 7301.
- Свидетельства QMP, trace, очереди, completion word и DMA registry перечислены в инвентаре артефактов (материал в рабочем архиве). Итоговый профиль: отчёт приёмки (материал в рабочем архиве), отчёт IOMMU (материал в рабочем архиве).

## Границы

Это синтетический single-requester сценарий QEMU. Он подтверждает только карантин учётной записи и запрет ID после QI IQE при выключенной DMA translation. Он не подтверждает включённую DMA-изоляцию, production recovery sticky IQE, detach после успешной новой инвалидации, несколько requester-ов, timeout/ITE, DMA buffer/IOVA allocator, K8-регрессию или физическое оборудование. DEV-04 не закрыт.
