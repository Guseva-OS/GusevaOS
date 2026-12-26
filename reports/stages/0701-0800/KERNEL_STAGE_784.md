# Этап 784 — DEV-04: Device-TLB при непустом GSL IOVA

Дата: 28 ноября 2026 года  
Предэтапный Office Git snapshot: `8699f98f3e7abdb76f49716824a56c4330189904`  
Control Center: `DEV-04-784`  
Результат: свежая сборка и Intel q35/TCG QEMU acceptance PASS; DEV-04 остаётся частичным.

## Цель

Проверить Device-TLB invalidation при активной VT-d translation и уже опубликованном GSL отображении IOVA. В предыдущих активных профилях second-level root оставался пустым, поэтому они не подтверждали invalidation в контексте рабочего DMA mapping lifecycle.

## Изменения и доказательства

- Добавлен профиль `vtd-context-gsl-device-tlb-active-map` (режим 40). Он использует GSL для публикации requester `01:00.0`, VT-d context и read-only отображения IOVA `0x07000000` до включения `TE`.
- QMP проверил три записи second-level таблиц: root entry → directory entry 56 → leaf entry 0. Leaf указывает на адрес `page_root + 12288` с правами `P/R`; целевой маркер `0x47534c2d494f5641` подтверждён. Остальные проверенные записи остаются нулевыми.
- При `TE=1`/`QIES=1` повторно отклонены пять недопустимых Device-TLB аргументов без изменения descriptor sentinel. QEMU trace подтвердил последовательность Context-cache invalidation → IOTLB invalidation → WAIT `0x51490001` → Device-TLB SID `0x0100` для IOVA `0x07000000` → WAIT `0x51490002`.
- Cleanup отключил ATS, затем VT-d translation и QI. Все семь обнаруженных PCI-функций остались с Bus Master disabled; реальная DMA не выполнялась.
- EFI SHA-256: `cd59f32ba41d11629ffdaacc293ca9d048f1e5729aff9c6001ab27a06ab720fb`; EFI 2,178,048 байт. QEMU acceptance PASS, образ SHA-256 `7f53a58f97a00c7654ea8acc4dd77a14c1c1ce9067da4329cac2e34ba9ca8b14`, QEMU version not recorded (old qemu=16 was VT-d VER=0x10), q35/TCG, 128 МиБ, 1 CPU.
- Регрессия исходного Stage 783 (`vtd-context-gsl-device-tlb-active`) также прошла: прежний профиль сохранил пустую таблицу, пять отказов, WAIT и cleanup.

## Границы результата

Подтверждена гостевая QEMU-проверка GSL mapping и Device-TLB QI при включённой translation. Это не передача реального DMA и не проверка физического ATS/NIC. Отказ аппаратного ITE/timeout, SMP, полная K8-регрессия и физическая приёмка остаются открытыми; DEV-04 не закрыт. Stage 783 остаётся отдельным тестом активных отказов при пустом корне.

## Артефакты

- Сборка и QMP snapshots: `TEMP/stage784-vtd-gsl-device-tlb-mapped/`.
- Основные исходники и контрольные суммы перечислены в инвентаре Stage 784 (материал в рабочем архиве).
- Сводка этапа для Control Center: DEV-04 Stage 784 (материал в рабочем архиве).

