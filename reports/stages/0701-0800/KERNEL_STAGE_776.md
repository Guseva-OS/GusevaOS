# Этап 776 — DEV-04: изоляция multi-requester при QI IQE

Дата: 28 ноября 2026 года  
Предэтапный Office Git snapshot: `c5f0cc4126da10f196af2ad9c1949cbbbcb795ce`  
Control Center: `DEV-04-776`  
Результат этапа: выполнен; карточка передаётся на проверку. Пункт DEV-04 в целом остаётся частичным.

## Цель и результат

Проверить одновременно два независимых PCI EDU requester с отдельными DID, VT-d second-level root, таблицами и IOVA mapping. Индуцировать ошибочный queued-invalidation descriptor для requester `00:04.0` и убедиться, что fail-closed обработка сохраняет независимый контекст `00:05.0`.

Гостевой сценарий зарегистрировал `00:04.0` и `00:05.0` в разных доменах, выделил отдельные таблицы и создал read-only отображение второго requester на IOVA `0x07800000`. QEMU установил глобальный IQE в VT-d QI unit после teardown первого домена. Ядро запретило дальнейшее использование домена `00:04.0`; QMP снимок подтвердил, что контекст и mapping `00:05.0`, его PT-pool bitmap и кадры таблиц/данных сохранились.

IQE является отказом очереди всего VT-d unit. Результат не утверждает, что ошибка QI локализована одним requester, что sibling продолжает передавать DMA при отказавшем unit, или что проверена реальная NIC.

## Проверки

- Native: `GUSEVA_PLATFORM_DMA_MULTI_REQUESTER_ONLY=1 python -m unittest tests.kernel.test_platform.PlatformTests.test_common_objects_and_devices` — 1/1 PASS за 18.336 с. Проверены разные DID/root, запрет чужой мутации, карантин/отсоединение одного домена при сохранении второго.
- Сборка: `python tools/host/build.py --out TEMP/stage776-multi-requester-iqe --platform-case рабочий-стол --iommu-test vtd-dma-gsl-pmm-iqe-multi` — PASS; 9 компонентов, EFI 2 179 072 байта, дисковый образ 17 825 792 байта.
- Гостевая приёмка: `python tools/host/qemu_acceptance.py --build TEMP/stage776-multi-requester-iqe --iommu-profile intel --timeout 60` — PASS на QEMU version not recorded (old qemu=16 was VT-d VER=0x10), q35/TCG, 128 МиБ, один CPU. Итоговый fingerprint совпал с собранным образом.
- QEMU/QMP машинный отчёт: `TEMP/stage776-multi-requester-iqe/iommu-discovery-intel-report.json`: DID 1/2, distinct roots, global QI IQE, `secondary_context_and_mapping_preserved_after_global_iqe=true`, таблицы и data frames второго requester остались выделенными, `per_requester_qi_failure_claimed=false`.
- UART подтвердил фактически назначенный EDU BAR0 `0x81100000`; проверка больше не предполагает фиксированный BAR. В serial логе есть `DMA MULTI` и итог `IOMMU TEST PASS`.

## Ограничения и открытые пункты

- Тест использует два эмулируемых EDU requester, а не физическую сетевую карту или произвольные устройства.
- Ошибка QI глобальна для VT-d unit. Контекст соседнего requester и его ресурсы сохранены в снимке, но аппаратная DMA после глобального IQE не заявляется.
- Не проверены ITE/timeout, SMP, физическое оборудование и полная K8-регрессия. Этап не закрывает DEV-04 целиком.
- Свежий пользовательский образ в `TEMP/demo-active` проверяет обычный профиль «рабочий стол»; специализированный multi-requester профиль и его QMP-артефакты находятся отдельно в `TEMP/stage776-multi-requester-iqe`.

## Изменённые исходники относительно snapshot

| Файл | Назначение | Добавлено | Удалено |
| --- | --- | ---: | ---: |
| `src/boot/uefi/x86_64/uefi_entry.S` | Передача test-mode 36 из UEFI в ядро | 2 | 2 |
| `src/kernel/arch/x86_64/platform_codegen.py` | Независимый второй EDU context, динамический BAR и QI сценарий | 46 | 28 |
| `src/kernel/core/kernel.gsl` | Инициализация второго requester и его PMM-backed mapping | 65 | 13 |
| `tests/kernel/test_platform.py` | Native multi-requester lifecycle и sibling-preservation | 63 | 0 |
| `tools/host/build_impl.py` | Идентификатор тестового профиля сборки | 5 | 3 |
| `tools/host/qemu_acceptance.py` | QMP capture и проверки контекста, PTE и ресурсов второго requester | 140 | 37 |

Всего по шести исходным файлам: 321 строка добавлена, 83 удалены, net +238 относительно начала этапа. Сгенерированный код вручную не изменялся.

## Созданные документы

| Файл | Назначение | Строк |
| --- | --- | ---: |
| `docs/stages/KERNEL_STAGE_776.md` | Этот отчёт с критерием, доказательствами и границами | 57 |
| `docs/reports/control-center/DEV-04-DMA-MULTI-REQUESTER-776.md` | Краткое резюме в истории карточки Control Center | 16 |
| `TEMP/stage776-artifact-inventory.md` | Файловый инвентарь изолированной сборки и QEMU evidence | 36 |

## Артефакты

- EFI SHA-256: `381125c0be601ca42bf2564b00fc57d6264b8669c8aea7489de003d897bf38d7`.
- Дисковый образ SHA-256: `9c4cbd7c049462894743729355c456ca2278c2162477e48eb5d06ee99daf3d3a`.
- Полный список ключевых доказательств и размеры: инвентарь Stage 776 (материал в рабочем архиве).

