# Architecture / Архитектура

![Architecture overview](overview.webp)

The diagram is a conceptual view of responsibilities, not an exact execution or hardware routing graph.

```mermaid
flowchart TD
    A["Applications & desktop"] --> I["Controlled component interfaces"]
    S["File services, packages, diagnostics, service dispatcher"] --> I
    I --> K["Kernel: memory, scheduling, IPC, capabilities"]
    K --> H["x86-64 hardware platform"]
    S --> D["Device services and drivers"]
    D --> H
```

## Design principles

- Isolation of system components and explicit resource permissions.
- Separation of general kernel mechanisms from service-specific operations.
- Observable component readiness, lifecycle and resource accounting.
- Explicit outcomes for completed, failed and interrupted operations.

## Принципы архитектуры

Ядро обеспечивает базовые механизмы выполнения, управления памятью, ресурсами и межкомпонентного взаимодействия. Системные службы выполняют специализированные функции в рамках выданных полномочий.

Диспетчер учитывает зависимости и готовность служб. Завершение работы предусматривает отдельный учёт результата операции и освобождения ресурсов.

Эта схема не является полным описанием ABI, реализации драйверов или политик защиты. Границы аппаратной и многопроцессорной приёмки рассматриваются отдельно.

[Official development diary](https://osguseva.ru/diary.html)

## Orderly service lifecycle / Штатный жизненный цикл

![Conceptual service lifecycle](service-lifecycle.webp)

This illustration describes an orderly path, not all failure or cancellation transitions.
