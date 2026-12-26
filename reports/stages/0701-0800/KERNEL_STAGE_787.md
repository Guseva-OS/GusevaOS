# Этап 787 — DEV-04: IQE после публикации Device-TLB

Статус: **завершён по ограниченному критерию этапа; DEV-04 остаётся частично выполненным**.

## Цель

Проверить реакцию VT-d на некорректный Device-TLB descriptor, уже опубликованный вместе с WAIT, и убедиться, что IQE останавливает очередь до WAIT, а GSL DMA-домен переводится в карантин без освобождения контекста и отображений.

## Результат

- Свежая сборка профиля `vtd-context-gsl-device-tlb-active-iqe-postpub` прошла: EFI 2,179,072 байта; SHA-256 `38cd06ca3043c1634b56f84fdac0dc640ab0201f24aa5a11ed5f7cf670c6f456`.
- Intel q35/TCG QEMU version not recorded (old qemu=16 was VT-d VER=0x10), 128 МиБ, 1 CPU: acceptance **PASS**. QEMU установил `FSTS.IQE=1`, `FSTS.ITE=0`; `IQH=48`, `IQT=80`, WAIT completion остался `0`.
- QMP snapshot подтвердил порядок в QI ring: context-cache descriptor, IOTLB descriptor, WAIT, некорректный Device-TLB descriptor и второй WAIT. Trace содержит фактически обработанный некорректный descriptor.
- Гостевой путь карантинировал активный GSL domain; повторная активация и сериализация отклонены, output sentinel не изменён; контекст и три mapping PTE сохранены, teardown пропущен. PCI Bus Master остался выключен.
- Повторные регрессии прошли: Stage 786 mode 42 (synthetic ITE после публикации) и Stage 784 mode 40 (Device-TLB invalidation с непустым mapping).

Это реальный IQE, который выставил эмулируемый VT-d в QEMU на специально испорченном descriptor. Это **не** аппаратный ITE/timeout, реальная DMA, физическое устройство или полная K8-регрессия. DEV-04 не закрывается этим этапом.

## Изменённые файлы

- `tools/host/build_impl.py` — новый тестовый профиль, mode 43.
- `src/boot/uefi/x86_64/uefi_entry.S` — передача тестовых VT-d таблиц для mode 43.
- `src/kernel/arch/x86_64/platform_codegen.py` — тестовая публикация испорченного Device-TLB descriptor и проверка IQE/карантина.
- `src/kernel/core/kernel.gsl` — конфигурация requester, context и mapping в тестовом профиле.
- `tools/host/qemu_acceptance.py` — проверка регистров, снимков QI ring и QEMU trace.
- `docs/stages/KERNEL_STAGE_787.md`, `docs/reports/control-center/DEV-04-DEVICE-TLB-IQE-POSTPUB-787.md`, roadmap, checklist, CHANGELOG — отчётность этапа.

Предэтапный Office Git snapshot: `d56e3a69b7c242c3fa3f16c1e3db9edbe1463a16`.

## Приёмка

| Критерий | Результат |
| --- | --- |
| Некорректный Device-TLB descriptor опубликован до наблюдения IQE | PASS, QEMU trace + QMP |
| IQE установлен; очередь остановилась до WAIT | PASS, `IQH=48`, `IQT=80`, completion `0` |
| Активный домен изолирован, повторные операции отказали без мутации | PASS, guest log + acceptance |
| Контекст/mapping сохранены, teardown не выполнялся | PASS, QMP snapshot + guest checks |
| PCI Bus Master остался выключен | PASS |
| Регрессии mode 42 и mode 40 | PASS / PASS |
| Реальный аппаратный timeout, DMA и физическое устройство | Не проверялись |

Инвентарь артефактов: `TEMP/stage787-vtd-device-tlb-postpub-iqe/stage787-artifact-inventory.md` (материал в рабочем архиве).

Поправка версии QEMU и повторная приёмка описаны в [Stage 788](../0701-0800/KERNEL_STAGE_788.md) и отчёте Control Center (материал в рабочем архиве).
