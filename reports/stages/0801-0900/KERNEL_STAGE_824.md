# Этап 824 — DEV-04: quarantine при синтетическом ICE после публикации Device-TLB

**Результат:** PASS в Intel q35/TCG headless QEMU. Карточка `DEV-04-660` остаётся в работе; этап подтверждает только отдельный отказный сценарий.

## Резерв и цель

- Предэтапный Office Git snapshot: `e330de270e0270091f7da21738ed0a3cd5bd2db5`, ветка `office/backup/stage-snapshots`.
- Проверить fail-closed поведение GSL DMA-домена, если ICE появляется после публикации Device-TLB descriptor и WAIT.
- Работа выполнялась в канонической папке `<локальная папка>`. Dev Shell и графический экран не открывались.

## Изменение

- Добавлен отдельный профиль `vtd-context-gsl-device-tlb-active-ice-postpub` (test mode 45). Он наследует активный GSL requester/mapping setup, публикует Device-TLB descriptor и WAIT, затем вводит синтетический FSTS ICE bit 5 через тестовый override.
- UEFI bridge теперь передаёт корневую, контекстную и paging таблицы этому профилю. До исправления profile 45 эти указатели были нулевыми и guest boot завершался fail-closed до основного сценария.
- Проверяется, что ICE приводит к карантину живого домена; descriptor/context/mapping остаются на месте; serializer отклоняет следующую операцию, не меняя output; teardown не запускается.
- Аппаратный FSTS остаётся `0`, то есть это именно синтетический status injection. Bus Master не включался, реальный DMA-трафик не выполнялся.

## Проверки

- `python -m py_compile tools/host/build_impl.py tools/host/qemu_acceptance.py src/kernel/arch/x86_64/platform_codegen.py` — **PASS**.
- `python tools/host/build.py --iommu-test vtd-context-gsl-device-tlb-active-ice-postpub --out work/stage824-ice-postpub-final4` — **PASS**.
- `python tools/host/qemu_acceptance.py --build work/stage824-ice-postpub-final4 --iommu-profile intel --timeout 120` — **PASS**, Intel q35/TCG, headless; GUP1 exit `7301`, IPC pending `0`, observer issues `0`.
- Регрессия существующего mode 44 `vtd-context-gsl-device-tlb-active-timeout`: свежая сборка и Intel q35/TCG headless QEMU — **PASS**. GSL bounded WAIT вернул timeout; активный домен quarantined, context/mapping сохранены, teardown не было; GUP1 exit `7301`, IPC pending `0`, observer issues `0`. Образ SHA-256 `977c9d2fed007a52d19f34352a865a62b86c05348e842b0d0f51b7b209936be5`.
- UART подтверждает: `synthetic ICE after Device-TLB descriptor and WAIT publication; real FSTS remains clear` и `post-publication ICE quarantined domain; descriptor retained; serializer refused without output mutation; teardown skipped`.
- QI head/tail достигли `0x50`; completion token — `0x51490002`; synthetic override адрес — `0x5b3b010`; GSTS/IQH/IQT/FSTS snapshot — `0xc4000000 / 0x50 / 0x50 / 0`.
- Образ SHA-256: `928b7a246bdf0900434aaa8d7b970065c9b31752ffdc775912a882b4a47f4cf6`; EFI: 2,190,336 байт; диск: 17,825,792 байта.

## Границы

Это синтетическая инъекция FSTS ICE в эмулируемом Intel VT-d профиле, а не аппаратно сгенерированный ICE, физическая DMA-передача или проверка NIC. Не подтверждены физическое оборудование, AMD IOMMU, SMP, production QI runtime и полная K8-регрессия. DEV-04 и карточка `DEV-04-660` не закрываются. Графический экран не запускался и не оценивался.

## Файлы и артефакты

Сводка DEV-04 в чек-листе также приведена в соответствие с этапами 823–824; критерии production runtime и физической DMA остались открытыми. Изменены восемь существующих файлов: пять исходных (UEFI bridge, GSL kernel, platform codegen, build implementation и QEMU acceptance) и три сводных документа (CHANGELOG, checklist, roadmap). Созданы три файла: этот отчёт (36 строк), отчёт Control Center (23 строки) и инвентарь (49 строк). Полные размеры, строки, хэши и diff относительно pre-stage snapshot перечислены в инвентаре этапа (материал в рабочем архиве). ICE QEMU report: `work/stage824-ice-final4-qemu.json`; timeout-regression report: `work/stage824-regression-mode44-qemu.json`; UART: `work/stage824-ice-postpub-final4/iommu-discovery-intel-boot.log`.

Источник определения FSTS bits: [Intel VT-d Architecture Specification, Rev. 5.0, §11.4.7.1](https://cdrdv2-public.intel.com/831418/vt-directed-io-spec.pdf).
