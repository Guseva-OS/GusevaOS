# Guseva OS

**Independent operating system · Custom x86-64 kernel · GSL programming language**

[Official website / Официальный сайт](https://osguseva.ru) | [Development diary / Дневник разработки](https://osguseva.ru/diary.html) | [Organization profile](https://github.com/Guseva-OS)

Guseva OS is an independently developed operating system with its own kernel and system programming language, isolated components and capability-based resource management. The project is developed by one developer using AI-assisted engineering, documentation and testing.

## Technical overview

| Area | Development scope |
|---|---|
| Kernel | x86-64 / UEFI, memory, scheduling, IPC and resource accounting |
| GSL | Custom system programming language and bootstrap toolchain |
| System services | Component readiness, dependencies, lifecycle and resource cleanup |
| Storage | File services, system packages and recovery |
| Network | Experimental network driver and authenticated status diagnostics |
| Desktop | Experimental graphical environment |
| Verification | Automated checks and QEMU acceptance profiles |

## Documentation

- [Architecture / Архитектура](architecture/README.md)
- [Selected test results / Результаты испытаний](reports/README.md)
- [Development milestones / История достижений](CHANGELOG.md)
- [Roadmap / План развития](ROADMAP.md)
- [GSL overview / Обзор языка](gsl-examples/README.md)
- [Visual materials / Визуальные материалы](screenshots/README.md)

## Status

Active development. Published results describe specific tested configurations; they do not imply production readiness or completion of all kernel acceptance criteria. The next major objective is kernel acceptance followed by physical hardware testing.

## О проекте

Guseva OS — самостоятельно разрабатываемая операционная система с собственным ядром, системным языком GSL, изолированными компонентами и управлением полномочиями и ресурсами.

Здесь собраны общедоступные материалы для знакомства с проектом: архитектурный обзор, избранные результаты испытаний и история разработки. Актуальные подробные отчёты публикуются в официальном дневнике.

Открыт к техническим обсуждениям и коммерческим предложениям. Связь — через [официальный сайт](https://osguseva.ru).

This repository contains documentation, not the kernel or compiler source tree. No software release is distributed here at this stage.

© Guseva OS. All rights reserved.
