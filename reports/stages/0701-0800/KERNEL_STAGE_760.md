# Этап 760 — DEV-04: PMM кадр сохраняется при IQE в гостевом teardown

**Дата:** 28 ноября 2026 года  
**Результат этапа:** PASS для целевого QEMU Intel VT-d/EDU сценария отказа.  
**Статус DEV-04/UI-09:** частично реализованы; остаются открытыми.

## Проверенный сценарий

Этап 759 подтвердил освобождение PMM-кадра после завершённого QI/WAIT и detach. Здесь проверен противоположный путь: teardown отправляет зарезервированный битом некорректный IOTLB descriptor, VT-d выставляет IQE и не завершает WAIT. Ядро не освобождает кадр и сохраняет домен в карантине.

QEMU/QMP evidence подтвердил:

- EDU requester `00:04.0` первоначально выполнил DMA в PMM-кадр `0x0010f000`; payload равен `0xdeadbeef`.
- Во время teardown Bus Master отключён, DMA leaf снят, registry/context остаются в `quarantined`/сохранённом состоянии.
- FSTS=`0x12` (IQE присутствует), IQH=`48`, IQT=`80`; WAIT completion token остаётся нулевым, QIES остаётся включённым.
- PMM bitmap по-прежнему помечает целевой кадр занятым; PMM snapshot и счётчики согласованы. Значит кадр не переиспользован после неподтверждённой инвалидации.
- После IQE не наблюдалось новой DMA-трансляции; Bus Master остаётся выключенным.

## Проверка

```powershell
python -m py_compile tools/host/qemu_acceptance.py src/kernel/arch/x86_64/platform_codegen.py
python tools/host/build.py --out TEMP/stage760-pmm-dma-iqe-rev19 --iommu-test vtd-dma-gsl-pmm-iqe
python tools/host/qemu_acceptance.py --build TEMP/stage760-pmm-dma-iqe-rev19 --iommu-profile intel --timeout 90
```

Компиляция Python, свежая EFI сборка и QEMU acceptance завершились с кодом 0; общий результат acceptance и `pmm_dma_iqe_quarantine` — PASS. Образ SHA-256 `f26da1284a7e0c4c71bdd841d9d1c3b497687cba5fb3d2e20b915eaa17c57b77`; EFI SHA-256 `1536e96a1d3fdd12a458b703667b378003ce11b603320af97c9effb8caa41e19`.

**Предэтапный Office snapshot:** `105f52c4060b62cc93f15292e35836693dc557ed` (`backup/stage-snapshots`).

## Границы вывода

Это отказной тестовый профиль на QEMU q35/TCG, одном CPU и Intel VT-d-модели с EDU, не физическая NIC и не общий производственный DMA-драйвер. Он подтверждает fail-closed сохранение кадра для проверенного IQE пути, но не весь recovery-контракт DEV-04, сетевые RX/TX, timeout/ITE, SMP, физическое оборудование или полную K8-регрессию. Статус DEV-04/UI-09 не закрывается этим этапом.

Артефакты и инвентарь файлов перечислены в инвентаре Stage 760 (материал в рабочем архиве); карточка Control Center — DEV-04 Stage 760 (материал в рабочем архиве).
