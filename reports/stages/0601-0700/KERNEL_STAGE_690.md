# Этап 690 — DEV-04: запрет повторной активации домена после карантина

**Статус: PASS в целевом QEMU отказном профиле. DEV-04 остаётся частично реализованным.**

## Цель

Укрепить результат этапа 689: убедиться, что GSL descriptor со статусом quarantine нельзя снова активировать после VT-d QI IQE и нельзя использовать для выдачи аппаратного requester ID.

## Реализация и результат

- Расширен test-only профиль `vtd-context-gsl-active-iqe`: после успешной первой invalidation GSL активирует requester domain EDU `00:04.0`, затем QEMU поднимает IQE на некорректном IOTLB descriptor до второго WAIT.
- Ядро переводит descriptor в quarantine. Повторный вызов `dma_домен_активировать` с теми же generation/domain/owner возвращает отказ; последующая проверка аппаратного ID также возвращает запрет.
- QMP подтвердил отсутствие изменения после попытки повторной активации: GSL header `(1196772180, 1, 255, 0, 2, 1, 1, 0)`, запись `(generation=1, domain=1, owner=1196772180, requester=32, status=3, context, root, page-root|AW=1)`. Счётчики active/quarantine/released: `0/1/0`.
- VT-d сохранил `GSTS=0x44000000` (TE=0, QIES=1), `IQH=64`, `IQT=96`, `FSTS=0x10`. Completion token `0x51490001` соответствует первому уже завершённому WAIT; trace показывает, что второй WAIT после IQE не исполнялся. Context entry не снималась, домен не освобождался.

## Проверки

- Предэтапный Git snapshot отправлен в `office/backup/stage-snapshots`: `80b7f549a56a7965987c72ba5e8b65b2efb6f59b` (`690 — запрет повторной активации GSL DMA-домена после карантина`).
- `python -m py_compile src/kernel/arch/x86_64/platform_codegen.py tools/host/build_impl.py tools/host/qemu_acceptance.py` — PASS.
- `python tools/host/build.py --iommu-test vtd-context-gsl-active-iqe --out TEMP/stage690-vtd-context-gsl-reactivation-denied` — PASS; EFI 1 978 368 байт, SHA-256 `eb120f154fb101b6819aa523101d05530aaa98ae1c9a236035544f6df80e0ed6`.
- `python tools/host/qemu_acceptance.py --build TEMP/stage690-vtd-context-gsl-reactivation-denied --iommu-profile intel --timeout 65` — PASS на QEMU version not recorded (old qemu=16 was VT-d VER=0x10) q35/TCG, 128 МиБ, 1 CPU. Desktop, mouse input и UART package execution прошли; exit code 7301.
- QMP snapshots, QEMU trace, completion word и registry внесены в инвентарь артефактов (материал в рабочем архиве). Итоговые данные: interactive report (материал в рабочем архиве), IOMMU report (материал в рабочем архиве).

## Границы

Это test-only single-requester сценарий QEMU. Он подтверждает отказ повторной активации карантинной записи, но не production DMA mapping, не включение DMA translation и не реальное DMA-ограничение. Bus Master и TE оставались выключены. Multi-requester, timeout/ITE, DMA buffer/IOVA allocator, K8 и физическая проверка остаются открытыми.
