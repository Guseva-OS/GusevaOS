[Все этапы](../README.md)

# Этапы 501–600

| Номер | Отчёт |
| ---: | --- |
| 600 | [Этап 600 — SAFE-05: rollback syscall 45 при отказе квоты](KERNEL_STAGE_600.md) |
| 599 | [Этап 599 — SAFE-05: атомарный отказ syscall 46 при отображённой странице](KERNEL_STAGE_599.md) |
| 598 | [Этап 598 — SAFE-05: независимое снятие смежных резервов syscall 45/46](KERNEL_STAGE_598.md) |
| 597 | [Этап 597 — SAFE-05: syscall 68 проверяет третий чанк GUP1-пакета](KERNEL_STAGE_597.md) |
| 596 | [Этап 596 — SAFE-05: syscall 68 проверяет следующий чанк GUP1-пакета](KERNEL_STAGE_596.md) |
| 595 | [Этап 595 — SAFE-05: syscall 68 проверяет PTE всего GUP1-пакета](KERNEL_STAGE_595.md) |
| 594 | [Этап 594 — SAFE-05: границы пакета syscall 68 из CPL3](KERNEL_STAGE_594.md) |
| 593 | [Этап 593 — SAFE-05: все однобитные requested_rights отклоняются syscall 68](KERNEL_STAGE_593.md) |
| 592 | [Этап 592 — SAFE-05: syscall 68 отклоняет старшие биты requested_rights](KERNEL_STAGE_592.md) |
| 591 | [Этап 591 — SAFE-05: syscall 68 запрещает приложению назначать права потомку](KERNEL_STAGE_591.md) |
| 590 | [Этап 590 — SAFE-05: истечение максимального допустимого timeout syscall 54](KERNEL_STAGE_590.md) |
| 589 | [Этап 589 — SAFE-05: timeout wait-any очищает waiter для повторного вызова](KERNEL_STAGE_589.md) |
| 588 | [Этап 588 — SAFE-05: переполнение максимального диапазона списка syscall 54](KERNEL_STAGE_588.md) |
| 587 | [Этап 587 — SAFE-05: CPL3-проверка границ wait-any до чтения буфера](KERNEL_STAGE_587.md) |
| 586 | [Этап 586 — SAFE-05: максимальный wait-any список через две PTE](KERNEL_STAGE_586.md) |
| 585 | [Этап 585 — SAFE-05: malformed запись syscall 54 через PTE](KERNEL_STAGE_585.md) |
| 584 | [Этап 584 — SAFE-05: syscall 54 отклоняет hole первой PTE](KERNEL_STAGE_584.md) |
| 583 | [Этап 583 — SAFE-05: гостевой syscall 54 через границу PTE](KERNEL_STAGE_583.md) |
| 582 | [Этап 582 — SAFE-05: syscall 49 отклоняет исполняемую первую PTE](KERNEL_STAGE_582.md) |
| 581 | [Этап 581 — SAFE-05: syscall 49 отклоняет исполняемую вторую PTE](KERNEL_STAGE_581.md) |
| 580 | [Этап 580 — SAFE-05: гостевой syscall 49 отклоняет cross-PTE поверхность атомарно](KERNEL_STAGE_580.md) |
| 579 | [Этап 579 — SAFE-05: syscall 49 читает RO/NX поверхность через две PTE](KERNEL_STAGE_579.md) |
| 578 | [Этап 578 — SAFE-05: syscall 49 читает гостевую User/RO/NX поверхность](KERNEL_STAGE_578.md) |
| 577 | [Этап 577 — SAFE-05: гостевая регрессия поверхности после RO/NX политики](KERNEL_STAGE_577.md) |
| 576 | [Этап 576 — SAFE-05: повреждённая вторая страница syscall 49](KERNEL_STAGE_576.md) |
| 575 | [Этап 575 — SAFE-05: RO/NX поверхность syscall 49 через две PTE](KERNEL_STAGE_575.md) |
| 574 | [Этап 574 — SAFE-05: syscall 49 читает RO/NX поверхность](KERNEL_STAGE_574.md) |
| 573 | [Этап 573 — SAFE-05: динамический дескриптор syscall 49 через границу PTE](KERNEL_STAGE_573.md) |
| 572 | [Этап 572 — SAFE-05: dynamic copy-in дескриптора syscall 49](KERNEL_STAGE_572.md) |
| 571 | [Этап 571 — SAFE-05: динамический native PTE resolver syscall 49](KERNEL_STAGE_571.md) |
| 570 | [Этап 570 — SAFE-05: syscall 47 на динамическом пользовательском буфере](KERNEL_STAGE_570.md) |
| 569 | [Этап 569 — SAFE-05: syscall 72 на динамическом отображении в native harness](KERNEL_STAGE_569.md) |
| 568 | [Этап 568 — SAFE-05: differential fuzz полного CPL3-диапазона](KERNEL_STAGE_568.md) |
| 567 | [Этап 567 — SAFE-05: syscall 72 на динамической странице и PTE-hole](KERNEL_STAGE_567.md) |
| 566 | [Этап 566 — SAFE-05: syscall 72 действительно проверяет права PTE](KERNEL_STAGE_566.md) |
| 565 | [Этап 565 — SAFE-05: replay и минимизация user_range](KERNEL_STAGE_565.md) |
| 564 | [Этап 564 — SAFE-05: воспроизводимость отказов native fuzz](KERNEL_STAGE_564.md) |
| 563 | [Этап 563 — SAFE-05: syscall 72 отклоняет адрес вне data-диапазона](KERNEL_STAGE_563.md) |
| 562 | [Этап 562 — SAFE-05: нижняя граница syscall 72 CAS в CPL3/QEMU](KERNEL_STAGE_562.md) |
| 561 | [Этап 561 — SAFE-05: границы syscall 72 CAS в CPL3/QEMU](KERNEL_STAGE_561.md) |
| 560 | [Этап 560 — SAFE-05: гостевой syscall 72 CAS](KERNEL_STAGE_560.md) |
| 559 | [Этап 559 — SAFE-05: проверка владельца timer source в wait-any](KERNEL_STAGE_559.md) |
| 558 | [Этап 558 — SAFE-05: владелец таймера при передаче handle между компонентами](KERNEL_STAGE_558.md) |
| 557 | [Этап 557 — SAFE-05: CPL3/QEMU максимальная задержка таймера](KERNEL_STAGE_557.md) |
| 556 | [Этап 556 — SAFE-05: исходный таймер срабатывает после отказа дубликата](KERNEL_STAGE_556.md) |
| 555 | [Этап 555 — SAFE-05: отказ второго активного таймера в CPL3/QEMU](KERNEL_STAGE_555.md) |
| 554 | [Этап 554 — SAFE-05: гостевая защита поколения таймера](KERNEL_STAGE_554.md) |
| 553 | [Этап 553 — SAFE-05: границы syscall 69/70 для таймеров](KERNEL_STAGE_553.md) |
| 552 | [Этап 552 — SAFE-05: native проверки отказов syscall 49](KERNEL_STAGE_552.md) |
| 551 | [Этап 551 — SAFE-05: syscall 54, список wait-any через границу PTE](KERNEL_STAGE_551.md) |
| 550 | [Этап 550 — SAFE-05: native fuzz списка wait-any, syscall 54](KERNEL_STAGE_550.md) |
| 549 | [Этап 549 — SAFE-05: native fuzz syscall 72 (CAS пользовательского слова)](KERNEL_STAGE_549.md) |
| 548 | [Этап 548 — SAFE-05: native fuzz передачи IPC-полномочий](KERNEL_STAGE_548.md) |
| 547 | [Этап 547 — SAFE-05: нативная проверка аргументов syscall 63](KERNEL_STAGE_547.md) |
| 546 | [Этап 546 — SAFE-05: нативная проверка CPL3-дескриптора syscall 68](KERNEL_STAGE_546.md) |
| 545 | [Этап 545 — SAFE-05: нативная проверка syscall 37, снимка памяти](KERNEL_STAGE_545.md) |
| 544 | [Этап 544 — SAFE-05: native fuzz syscall 55 / `p_payload_read`](KERNEL_STAGE_544.md) |
| 543 | [Этап 543 — SAFE-05: syscall 55 и динамический буфер ответа на PTE-hole](KERNEL_STAGE_543.md) |
| 542 | [Этап 542 — SAFE-05: syscall 63 и PTE-hole в аргументном векторе](KERNEL_STAGE_542.md) |
| 541 | [Этап 541 — SAFE-05: syscall 63 и динамический PTE-hole в descriptor запуска](KERNEL_STAGE_541.md) |
| 540 | [Этап 540 — SAFE-05: syscall 68 и динамический PTE-hole в GUP1-дескрипторе](KERNEL_STAGE_540.md) |
| 539 | [Этап 539 — SAFE-05: syscall 8 на динамической PTE-hole](KERNEL_STAGE_539.md) |
| 538 | [Этап 538 — SAFE-05: syscall 7 на динамической PTE-hole](KERNEL_STAGE_538.md) |
| 537 | [Этап 537 — SAFE-05: атомарный отказ syscall 47 на динамическом PTE-hole](KERNEL_STAGE_537.md) |
| 536 | [Этап 536 — SAFE-05: отказ syscall 6 на PTE-hole динамического буфера](KERNEL_STAGE_536.md) |
| 535 | [Этап 535 — SAFE-05: атомарный отказ syscall 17 на PTE-hole](KERNEL_STAGE_535.md) |
| 534 | [Этап 534 — SAFE-05: отказ syscall 32/33 на незамапленной PTE поверхности](KERNEL_STAGE_534.md) |
| 533 | [Этап 533 — SAFE-05: динамические поверхности syscall 32/33 через две PTE](KERNEL_STAGE_533.md) |
| 532 | [Этап 532 — SAFE-05: syscall 18 с динамическим описателем через границу PTE](KERNEL_STAGE_532.md) |
| 531 | [Этап 531 — SAFE-05: динамический снимок карты памяти syscall 37 через две PTE](KERNEL_STAGE_531.md) |
| 530 | [Этап 530 — SAFE-05: динамический выход syscall 17 через две PTE](KERNEL_STAGE_530.md) |
| 529 | [Этап 529 — SAFE-05: выходной снимок syscall 47 через две PTE](KERNEL_STAGE_529.md) |
| 528 | [Этап 528 — SAFE-05: атомарный отказ syscall 49 на PTE-дырке дескриптора](KERNEL_STAGE_528.md) |
| 527 | [Этап 527 — SAFE-05: успешный syscall 49 с дескриптором через границу PTE](KERNEL_STAGE_527.md) |
| 526 | [Этап 526 — SAFE-05: гостевой syscall 6 с пакетом через две PTE](KERNEL_STAGE_526.md) |
| 525 | [Этап 525 — SAFE-05: входной заголовок syscall 6 через границу PTE](KERNEL_STAGE_525.md) |
| 524 | [Этап 524 — SAFE-05: native fuzz входа syscall 6](KERNEL_STAGE_524.md) |
| 523 | [Этап 523 — SAFE-05: fuzz входного буфера syscall 8](KERNEL_STAGE_523.md) |
| 522 | [Этап 522 — SAFE-05: fuzz выходного буфера syscall 7](KERNEL_STAGE_522.md) |
| 521 | [Этап 521 — SAFE-05: fuzz входа syscall 18 и квот](KERNEL_STAGE_521.md) |
| 520 | [Этап 520 — SAFE-05: native fuzz снимка ресурсов syscall 17](KERNEL_STAGE_520.md) |
| 519 | [Этап 519 — SAFE-05: native fuzz диапазона поверхности syscall 49](KERNEL_STAGE_519.md) |
| 518 | [Этап 518 — SAFE-05: native fuzz системного снимка syscall 47](KERNEL_STAGE_518.md) |
| 517 | [Этап 517 — SAFE-05: differential fuzz выдачи IPC-заголовка](KERNEL_STAGE_517.md) |
| 516 | [Этап 516 — SAFE-05: descriptor и аргументы syscall 63 через PTE-границы](KERNEL_STAGE_516.md) |
| 515 | [Этап 515 — SAFE-05: syscall 63 копирует вектор аргументов через границу страниц](KERNEL_STAGE_515.md) |
| 514 | [Этап 514 — SAFE-05: гостевые отказы syscall 63 на пользовательских буферах](KERNEL_STAGE_514.md) |
| 513 | [Этап 513 — SAFE-05: гостевой сценарий динамических аргументов syscall 63](KERNEL_STAGE_513.md) |
| 512 | [Этап 512 — SAFE-05: differential fuzz resolver CPL3-отображений](KERNEL_STAGE_512.md) |
| 511 | [Этап 511 — SAFE-05: PTE-проверки и CPL3 copy-in](KERNEL_STAGE_511.md) |
| 510 | [Этап 510 — SAFE-05: PTE-проверки IPC-буферов](KERNEL_STAGE_510.md) |
| 509 | [Этап 509 — SAFE-05: воспроизводимый fuzz загрузочного манифеста](KERNEL_STAGE_509.md) |
| 508 | [Этап 508 — SAFE-05: воспроизводимый fuzz GUP1 и диапазонов пользовательской памяти](KERNEL_STAGE_508.md) |
| 507 | [Этап 507 — SAFE-04: сверка публичного syscall ABI](KERNEL_STAGE_507.md) |
| 506 | [Этап 506 — SAFE-04: CPL3-приёмка графического syscall 41](KERNEL_STAGE_506.md) |
| 505 | [Этап 505 — SAFE-04: аргументы графических syscall 42/43](KERNEL_STAGE_505.md) |
| 504 | [Этап 504 — SAFE-04: сверка доказательств диапазонного `p_reap`](KERNEL_STAGE_504.md) |
| 503 | [Этап 503 — SAFE-04: syscall 76 ограничивает нулевой учёт heap](KERNEL_STAGE_503.md) |
| 502 | [Этап 502 — SAFE-04: границы аргументов syscall 76](KERNEL_STAGE_502.md) |
| 501 | [Этап 501 — SAFE-04: syscall 76 отклоняет незарезервированный диапазон](KERNEL_STAGE_501.md) |
