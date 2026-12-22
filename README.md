# Guseva OS

**Independent operating system · Custom x86-64 kernel · GSL programming language**

[Official website / Официальный сайт](https://osguseva.ru) · [Development diary / Дневник разработки](https://osguseva.ru/diary.html) · [Demonstrations / Демонстрации](https://osguseva.ru/demonstrations.html)

Guseva OS is an independently developed operating system with its own kernel and system programming language. The project is developed by one developer with AI-assisted engineering, documentation and testing.

![Conceptual architecture of Guseva OS](architecture/overview.webp)

*Conceptual overview of the system, not an exact device-routing diagram.*

## Technical profile / Технический профиль

| Area | Development scope |
|---|---|
| Kernel | x86-64 / UEFI, memory, scheduling, IPC and resource accounting |
| GSL | Custom system programming language and bootstrap toolchain |
| System services | Component readiness, dependencies, lifecycle and resource cleanup |
| Storage | File services, system packages and recovery |
| Network | Experimental network driver and authenticated status diagnostics |
| Desktop | Experimental graphical environment |
| Verification | Automated checks and QEMU acceptance profiles |

## Inside the project / Внутри проекта

| GSL toolchain | Service lifecycle |
|---|---|
| [![Build toolchain](architecture/build-toolchain.webp)](gsl-examples/README.md) | [![Service lifecycle](architecture/service-lifecycle.webp)](architecture/README.md) |
| The documented GSL bootstrap build process. | Simplified orderly service lifecycle. |

## Selected milestones / Избранные результаты

| Stage | Reported result |
|---|---|
| 1124 | 42/42 software positions in the declared SAFE-09 scope; physical qualification remains separate |
| 1144 | K8: 336/336 tests, no skips, for the tested revision |
| 1155 | 64 guest lifecycle cycles; dependency-aware startup |
| 1162–1163 | Storage and service shutdown scenarios in QEMU |

These figures are historical project reports, not a current full acceptance result or an independent audit.

## Explore / Материалы

| Section | Contents |
|---|---|
| [Architecture / Архитектура](architecture/README.md) | Architectural principles and illustrations |
| [GSL / Системный язык](gsl-examples/README.md) | Language notation and compilation overview |
| [Verification / Испытания](reports/README.md) | Selected results with scope and limitations |
| [Visual materials / Демонстрации](screenshots/README.md) | Published demonstrations and conceptual illustrations |
| [Roadmap / План развития](ROADMAP.md) | Development priorities |
| [Milestones / История](CHANGELOG.md) | Selected development milestones |

## О проекте

Guseva OS — самостоятельно разрабатываемая операционная система с собственным ядром, системным языком GSL, изолированными компонентами и управлением полномочиями и ресурсами.

Основная задача — завершить программную приёмку ядра и подготовить переход к испытаниям на физическом оборудовании. Публичные материалы описывают текущее направление и конкретные проверенные сценарии, а не утверждают готовность ОС к промышленной эксплуатации.

Открыт к техническим обсуждениям и коммерческим предложениям. Связь — через [официальный сайт](https://osguseva.ru).

This repository contains documentation, not the kernel or compiler source tree. No software release is distributed here at this stage.

© Guseva OS. All rights reserved.
