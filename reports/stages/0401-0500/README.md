[Все этапы](../README.md)

# Этапы 401–500

| Номер | Отчёт |
| ---: | --- |
| 500 | [Этап 500 — SAFE-04: каскад PIC при нескольких IRQ lease](KERNEL_STAGE_500.md) |
| 499 | [Этап 499 — SAFE-04: повторная QEMU-приёмка диапазонной очистки `p_reap`](KERNEL_STAGE_499.md) |
| 498 | [Этап 498 — SAFE-04: маскирование IRQ при аварийном завершении владельца](KERNEL_STAGE_498.md) |
| 497 | [Этап 497 — SAFE-04: неверный тип полномочия для IRQ wait](KERNEL_STAGE_497.md) |
| 496 | [Этап 496 — SAFE-04: MMIO handle отклонён IRQ ACK](KERNEL_STAGE_496.md) |
| 495 | [Этап 495 — SAFE-04: неверный IRQ ACK сохраняет pending-событие](KERNEL_STAGE_495.md) |
| 494 | [Этап 494 — SAFE-04: неверный тип handle в IRQ ACK](KERNEL_STAGE_494.md) |
| 493 | [Этап 493 — SAFE-04: IRQ handle не авторизует port-I/O](KERNEL_STAGE_493.md) |
| 492 | [Этап 492 — SAFE-04: устаревший IRQ arm после повторной выдачи](KERNEL_STAGE_492.md) |
| 491 | [Этап 491 — SAFE-04: устаревший IRQ release после повторной выдачи](KERNEL_STAGE_491.md) |
| 490 | [Этап 490 — SAFE-04: отзыв IRQ lease до подтверждения события](KERNEL_STAGE_490.md) |
| 489 | [Этап 489 — SAFE-04: смежные Port leases и типы ресурсов](KERNEL_STAGE_489.md) |
| 488 | [Этап 488 — SAFE-04: конфликт частично перекрывающихся Port-деклараций](KERNEL_STAGE_488.md) |
| 487 | [Этап 487 — SAFE-04: отказ по квоте device lease и повторная выдача](KERNEL_STAGE_487.md) |
| 486 | [Этап 486 — SAFE-04: повторное поколение Port lease и syscall 21/22](KERNEL_STAGE_486.md) |
| 485 | [Этап 485 — SAFE-04: точные границы device leases](KERNEL_STAGE_485.md) |
| 484 | [Этап 484 — SAFE-04: диапазон верхних адресов Port I/O syscall 21/22](KERNEL_STAGE_484.md) |
| 483 | [Этап 483 — SAFE-04: верхняя граница аргумента Port I/O syscall 21/22](KERNEL_STAGE_483.md) |
| 482 | [Этап 482 — SAFE-04: граница каталога ресурсов syscall 28](KERNEL_STAGE_482.md) |
| 481 | [Этап 481 — SAFE-04: переполненный индекс ресурса syscall 28](KERNEL_STAGE_481.md) |
| 480 | [Этап 480 — SAFE-04: повторное использование слота MMIO](KERNEL_STAGE_480.md) |
| 479 | [Этап 479 — SAFE-04: отзыв MMIO lease прекращает syscall 23/24](KERNEL_STAGE_479.md) |
| 478 | [Этап 478 — SAFE-04: верхний MMIO-адрес вне lease syscall 23/24](KERNEL_STAGE_478.md) |
| 477 | [Этап 477 — SAFE-04: сверка доказательства владельца syscall 8](KERNEL_STAGE_477.md) |
| 476 | [Этап 476 — SAFE-04: повторная проверка native `p_reap` и host I/O](KERNEL_STAGE_476.md) |
| 475 | [Этап 475 — SAFE-04: незарегистрированные syscall-слоты внутри ABI](KERNEL_STAGE_475.md) |
| 474 | [Этап 474 — SAFE-04: отказ syscall 39 без права чтения фокуса](KERNEL_STAGE_474.md) |
| 473 | [Этап 473 — SAFE-04: графические syscall без `display_output`](KERNEL_STAGE_473.md) |
| 472 | [Этап 472 — SAFE-04: генерируемый sweep диапазонов `p_reap`](KERNEL_STAGE_472.md) |
| 471 | [Этап 471 — SAFE-04: диапазонный набор для `p_reap`](KERNEL_STAGE_471.md) |
| 470 | [Этап 470 — SAFE-04: CPL3-диапазон 4096 страниц и очистка `p_reap`](KERNEL_STAGE_470.md) |
| 469 | [Этап 469 — SAFE-04: диапазонная очистка пользовательских таблиц страниц в `p_reap`](KERNEL_STAGE_469.md) |
| 468 | [Этап 468 — SAFE-04 × MEM-17: защита общего кадра при физическом OOM](KERNEL_STAGE_468.md) |
| 467 | [Этап 467 — SAFE-04: квотный отказ syscall 35 при отказе PMM вернуть таблицу](KERNEL_STAGE_467.md) |
| 466 | [Этап 466 — SAFE-04: квотный отказ syscall 35 без частичного отображения](KERNEL_STAGE_466.md) |
| 465 | [Этап 465 — SAFE-04: отказ кадра данных syscall 35 при существующей таблице страниц](KERNEL_STAGE_465.md) |
| 464 | [Этап 464 — SAFE-04: отказ PMM при создании leaf page table syscall 35](KERNEL_STAGE_464.md) |
| 463 | [Этап 463 — SAFE-04: отказ PMM при создании map-метаданных syscall 35](KERNEL_STAGE_463.md) |
| 462 | [Этап 462 — SAFE-04: отказ PMM при создании reverse-метаданных syscall 35](KERNEL_STAGE_462.md) |
| 461 | [Этап 461 — SAFE-04: отказ PMM при создании метаданных syscall 35](KERNEL_STAGE_461.md) |
| 460 | [Этап 460 — COMP-07: очистка поколения при постоянном supervisor](KERNEL_STAGE_460.md) |
| 459 | [Этап 459 — SAFE-04: откат syscall 35 при двойном отказе PMM](KERNEL_STAGE_459.md) |
| 458 | [Этап 458 — SAFE-04: отказ возврата пустой таблицы страниц](KERNEL_STAGE_458.md) |
| 457 | [Этап 457 — SAFE-04: атомарный отказ syscall 36 при ошибке PMM](KERNEL_STAGE_457.md) |
| 456 | [Этап 456 — SAFE-04: повторное освобождение страницы syscall 36](KERNEL_STAGE_456.md) |
| 455 | [Этап 455 — SAFE-04: syscall 36 сохраняет непустую таблицу страниц](KERNEL_STAGE_455.md) |
| 454 | [Этап 454 — SAFE-04: возврат пустой таблицы страниц через syscall 36](KERNEL_STAGE_454.md) |
| 453 | [Этап 453 — SAFE-04: отсутствующая PTE внутри стека syscall 73](KERNEL_STAGE_453.md) |
| 452 | [Этап 452 — SAFE-04: приём максимального стека syscall 73](KERNEL_STAGE_452.md) |
| 451 | [Этап 451 — SAFE-04: границы описателя стека syscall 73](KERNEL_STAGE_451.md) |
| 450 | [Этап 450 — SAFE-04: NX-страница как точка входа syscall 73](KERNEL_STAGE_450.md) |
| 449 | [Этап 449 — SAFE-04: повторное создание CPL3-потока syscall 73](KERNEL_STAGE_449.md) |
| 448 | [Этап 448 — SAFE-04: квота дополнительного потока syscall 73](KERNEL_STAGE_448.md) |
| 447 | [Этап 447 — SAFE-04: границы пользовательской памяти для syscall 73](KERNEL_STAGE_447.md) |
| 446 | [Этап 446 — SAFE-04: запрет каталогового запуска без полномочия](KERNEL_STAGE_446.md) |
| 445 | [Этап 445 — SAFE-04: отказ syscall 68 без полномочия запуска](KERNEL_STAGE_445.md) |
| 444 | [Этап 444 — SAFE-04: отказ syscall 63 без полномочия запуска](KERNEL_STAGE_444.md) |
| 443 | [Этап 443 — SAFE-04: полномочие ожидания завершения компонента](KERNEL_STAGE_443.md) |
| 442 | [Этап 442 — SAFE-04: отказ syscall 38 без полномочия управления фокусом](KERNEL_STAGE_442.md) |
| 441 | [Этап 441 — SAFE-04: повторная приёмка syscall 12 в текущем runtime](KERNEL_STAGE_441.md) |
| 440 | [Этап 440 — SAFE-04: отказ незарезервированного syscall 0](KERNEL_STAGE_440.md) |
| 439 | [Этап 439 — SAFE-04: неизвестный syscall с номером U64_MAX](KERNEL_STAGE_439.md) |
| 438 | [Этап 438 — SAFE-04: проверка незарезервированного syscall 50](KERNEL_STAGE_438.md) |
| 437 | [Этап 437 — COMP-08: повторное создание компонентов и границы поколений](KERNEL_STAGE_437.md) |
| 436 | [Этап 436 — COMP-07: успешная горячая замена и drain](KERNEL_STAGE_436.md) |
| 435 | [Этап 435 — COMP-07: отказ неготового поколения](KERNEL_STAGE_435.md) |
| 434 | [Этап 434 — COMP-07: READY handoff живого GUP1-кандидата](KERNEL_STAGE_434.md) |
| 433 | [Этап 433 — COMP-07: переключение живого IPC-маршрута](KERNEL_STAGE_433.md) |
| 432 | [Этап 432 — COMP-07: запуск полученного пакета через supervisor](KERNEL_STAGE_432.md) |
| 431 | [Этап 431 — COMP-07: гостевая приёмка COM1](KERNEL_STAGE_431.md) |
| 430 | [Этап 430 — IPC-05: восстановление syscall 53 в текущем runtime](KERNEL_STAGE_430.md) |
| 429 | [Этап 429 — SAFE-04: включённые границы геометрии syscall 49](KERNEL_STAGE_429.md) |
| 428 | [Этап 428 — SAFE-04: верхние пределы геометрии syscall 49](KERNEL_STAGE_428.md) |
| 427 | [Этап 427 — SAFE-04: границы геометрии syscall 49](KERNEL_STAGE_427.md) |
| 426 | [Этап 426 — SAFE-04: syscall 49 и read-only PTE](KERNEL_STAGE_426.md) |
| 425 | [Этап 425 — SAFE-04: крайние координаты syscall 49](KERNEL_STAGE_425.md) |
| 424 | [Этап 424 — SAFE-04: невыровненный описатель syscall 49](KERNEL_STAGE_424.md) |
| 423 | [Этап 423 — SAFE-04: PTE-граница описателя syscall 49](KERNEL_STAGE_423.md) |
| 422 | [Этап 422 — SAFE-04: переполнение диапазона описателя syscall 49](KERNEL_STAGE_422.md) |
| 421 | [Этап 421 — SAFE-04: границы геометрии поверхности syscall 49](KERNEL_STAGE_421.md) |
| 420 | [Этап 420 — SAFE-04: неизвестный формат поверхности syscall 49](KERNEL_STAGE_420.md) |
| 419 | [Этап 419 — SAFE-04: syscall 49 без display_output](KERNEL_STAGE_419.md) |
| 418 | [Этап 418 — SAFE-04: syscall 47 без полномочия чтения статистики](KERNEL_STAGE_418.md) |
| 417 | [Этап 417 — SAFE-04: размеры выходного снимка syscall 47](KERNEL_STAGE_417.md) |
| 416 | [Этап 416 — SAFE-04: syscall 47 и отсутствующая PTE](KERNEL_STAGE_416.md) |
| 415 | [Этап 415 — SAFE-04: syscall 49 отклоняет поверхность с отсутствующей PTE](KERNEL_STAGE_415.md) |
| 414 | [Этап 414 — SAFE-04: полномочие проверки идентичности syscall 56](KERNEL_STAGE_414.md) |
| 413 | [Этап 413 — SAFE-04: syscall 48 отклоняет неполное полномочие восстановления](KERNEL_STAGE_413.md) |
| 412 | [Этап 412 — SAFE-04: отдельная проверка переполнения диапазона](KERNEL_STAGE_412.md) |
| 411 | [Этап 411 — SAFE-04: права CPL3-страницы для IPC receive](KERNEL_STAGE_411.md) |
| 410 | [Этап 410 — SAFE-04: верхние CPL3-указатели в IPC syscall 6–8](KERNEL_STAGE_410.md) |
| 409 | [Этап 409 — SAFE-04: syscall 6 send-буфер через границу PTE](KERNEL_STAGE_409.md) |
| 408 | [Этап 408 — SAFE-04: syscall 7 и буфер приёма через границу PTE](KERNEL_STAGE_408.md) |
| 407 | [Этап 407 — SAFE-04: граница пользовательской страницы в syscall 8](KERNEL_STAGE_407.md) |
| 406 | [Этап 406 — SAFE-04: отказ syscall 8 чужому CPL3-владельцу](KERNEL_STAGE_406.md) |
| 405 | [Этап 405 — SAFE-04: владелец и поколение билета syscall 8](KERNEL_STAGE_405.md) |
| 404 | [Этап 404 — SAFE-04: привязка ответа syscall 8 к запросу](KERNEL_STAGE_404.md) |
| 403 | [Этап 403 — SAFE-04: размер ответа syscall 8](KERNEL_STAGE_403.md) |
| 402 | [Этап 402 — SAFE-04: границы тайм-аута syscall 7](KERNEL_STAGE_402.md) |
| 401 | [Этап 401 — SAFE-04: верхняя граница IPC payload syscall 6](KERNEL_STAGE_401.md) |
