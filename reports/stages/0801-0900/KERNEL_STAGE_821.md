# Этап 821 — DEV-04: синхронная GSL-транзакция global VT-d QI

**Результат:** PASS в targeted Native и двух headless Intel q35/TCG QEMU-профилях. DEV-04 и карточка `DEV-04-660` остаются частичными.

## Резерв и цель

- Предэтапный Office Git snapshot: `120167d8ae8a89c38591bc6fd4298581a4a49bef`, ветка `office/backup/stage-snapshots`.
- Свести проверку статуса, сериализацию Context-cache/IOTLB/WAIT, публикацию IQT и bounded WAIT в одно machine-only GSL-действие. Цель — убрать разрозненные вызовы из гостевого test path, сохранив отказ до мутации при неверных аргументах, статусе VT-d или не-idle QI ring.
- Работа выполнена только в канонической папке `<локальная папка>`. Dev Shell и экранные кадры не открывались.

## Реализация

- `dma_qi_глобальную_инвалидацию_выполнить` проверяет выравнивание/границы base, QI ring и completion, токен, лимит опроса, TE=0, QIES=1, чистые GSTS/FSTS и допустимые IQH/IQT. Не-idle ring отклоняется до записи.
- GSL использует существующий атомарно-предварительно-проверяемый builder, очищает completion, публикует IQT типизированным GSL MMIO-действием, затем вызывает bounded WAIT. Коды результата различают invalid argument, completion, timeout, VT-d fault/status и отказ не-idle ring.
- QEMU test path вызывает одну транзакцию после включения QIES. Native проверяет регистрацию action и отказ некорректных аргументов до MMIO; QEMU success и post-publication IQE acceptance требуют marker единого GSL-пути.

## Проверки

- `python -m py_compile src/kernel/arch/x86_64/platform_codegen.py tests/kernel/test_platform.py tools/host/qemu_acceptance.py` — **PASS**.
- `python -m unittest tests.compiler.test_ports -v` — **6/6 PASS**.
- `python -m unittest tests.kernel.test_platform.PlatformTests.test_dma_domain_lifecycle -v` — **1/1 PASS**; GSL action компилируется в Native-совместимом kernel объекте, invalid input отклоняется до MMIO.
- Свежая сборка QEMU-профиля `vtd-context-gsl-device-tlb-active-map` — **PASS**. EFI 2 189 312 байт, SHA-256 `ebce729aacd50974669496195d7c822ac3642d085e20bdf891cc87720403c565`; образ SHA-256 `3f8a9a542335817d6faf74b3cc2aa9587a5a1777c167eba2bb93c147c6a5232d`.
- Headless QEMU 11.1.0, q35/TCG, 128 MiB: active-map + Device-TLB acceptance **PASS**. QEMU подтвердил completion `0x51490002`, mapped IOVA `0x07000000`, корректное завершение ATS/translation teardown; PCI Bus Master оставался выключен для всех 7 функций. Новый UART marker подтверждает единую GSL-транзакцию.
- Отдельный свежий профиль `vtd-context-gsl-device-tlb-active-iqe-postpub` — **PASS**. QEMU установил IQE после намеренно неверного descriptor; GSL WAIT остановился на fault/status, domain quarantine сохранил context/mapping, reactivation отклонена, teardown не выполнялся, Bus Master выключен. Acceptance: `PASS_QEMU_IQE_FAIL_CLOSED`.

## Границы

Это синхронная, сериализованная, machine-only bootstrap-транзакция в одном CPU QEMU test path при TE=0. Она не является общей конкурентной/асинхронной production-службой QI. Проверены эмулируемые Intel VT-d success и IQE; реальная DMA/NIC, физическое устройство, SMP, hardware timeout/ITE и полная K8-регрессия не подтверждены. При timeout/fault память и отображения должны оставаться pinned/quarantined; безопасный произвольный teardown не заявляется. DEV-04 остаётся открытым.

## Файлы этапа

- Код GSL, codegen, targeted Native/QEMU acceptance, записи этапа и контрольные отчёты перечислены в инвентаре (материал в рабочем архиве).
