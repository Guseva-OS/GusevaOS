# Этап 761 — DEV-04: проверка IQE/ITE в ограниченном QI ожидании

**Дата:** 28 ноября 2026 года  
**Результат:** частичный PASS: успешный QI и регрессия IQE подтверждены в QEMU; реальный ITE/Device-TLB timeout не вызван.  
**Статус DEV-04/UI-09:** остаются частичными.

## Изменение

Ограниченное ожидание завершения QI в generated x86-64 пути теперь проверяет sticky IQE и ITE до постановки очереди, при каждом чтении completion и перед подтверждением успеха. При любом из этих статусов путь уходит в fail-closed ошибку; код не стирает статус ошибочной записи и не считает WAIT завершённым.

## Проверки

1. Python codegen прошёл `py_compile`.
2. Профиль `vtd-context-gsl-qi` собран заново и прошёл QEMU Intel VT-d acceptance: context-cache global → IOTLB global → WAIT; token `0x51490001` подтверждён, TE остался выключен, затем QIES корректно отключён. Image SHA-256 `37ea74101df28c28b4cdfb92146169f146455e255b3b9a5bf9a983fa50b93392`; EFI SHA-256 `a0c47c66e8ed346473767bc43344c424885fa7354560d583347bcdd8f9ea056d`.
3. После изменения повторно собран профиль этапа 760 `vtd-dma-gsl-pmm-iqe`; QEMU acceptance и `pmm_dma_iqe_quarantine` снова PASS, кадр остался удержан. Image SHA-256 `6c956ce4ee63bdec3e53fec2b166da9f5daaa62ee78f057d2195b066be0e7346`; EFI SHA-256 `05f999d2a4f65e940b58779793e98a1f29db7b3860f84d62c8eb245e01e405cf`.

Предэтапный Office Git snapshot: `97af5333b5c21fd7edf0ed9cc84a5d015e69e04b` (`backup/stage-snapshots`).

## Непроверенная граница

QEMU-профили подтвердили штатное завершение и отдельный IQE regression, но не сгенерировали ITE. ITE в Intel VT-d относится к тайм-ауту ответа Device-TLB invalidation; текущий EDU-сценарий использует context-cache/IOTLB/WAIT и не включает ATS/Device-TLB. Поэтому Stage 761 не является доказательством аппаратного ITE timeout handling. См. [Intel VT-d specification](https://cdrdv2-public.intel.com/831418/vt-directed-io-spec.pdf). Полный ITE, timeout/recovery, production DMA lifecycle, физическая NIC и K8-регрессия остаются открытыми. DEV-04/UI-09 не закрываются.

Артефакты перечислены в инвентаре Stage 761 (материал в рабочем архиве); карточка Control Center — DEV-04 Stage 761 (материал в рабочем архиве).
