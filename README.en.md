<p align="center"><img src="assets/guseva-keynote.webp" alt="Guseva OS — Independent by design" width="100%"></p>
<p align="center"><a href="README.md">Русская версия</a> · <a href="https://osguseva.ru">Official website</a> · <a href="https://osguseva.ru/diary.html">Development diary</a></p>

<h1 align="center">An operating system, built from its own kernel.</h1>
<p align="center">An independent x86-64 operating system project.<br>A custom kernel, the GSL systems language and component architecture.</p>

---

## Current results

<!-- project-status:start -->

**Latest published report:** [Stage 1357](reports/stages/1301-1400/KERNEL_STAGE_1357.md) · 1306 reports.

**Latest confirmed full K8:** 887/887 passed, 0 skipped. Build 1356. [K8 report for stage 1356](reports/stages/1301-1400/KERNEL_STAGE_1356.md).

Compiler: 45 · Kernel: 506 · Integration: 336.

<!-- project-status:end -->

<p align="center"><a href="reports/README.md">Verification results →</a></p>

---

## See it running

<p align="center"><a href="https://osguseva.ru/launch-from-hub.html"><img src="https://osguseva.ru/stage-236-qemu.webp" alt="Historical Guseva OS experimental desktop capture, QEMU stage 236" width="100%"></a></p>

**An actual experimental system capture, not a mockup.** Stage 236 demonstrated desktop → Hub → terminal → restored desktop. It is an early demonstration, not the current build.

[Explore the demonstration →](https://osguseva.ru/launch-from-hub.html)

---

## Three technologies. One architecture.

| Custom kernel | GSL | Components |
| --- | --- | --- |
| Memory, scheduling, IPC and explicit capabilities. | Custom systems language and bootstrap toolchain. | Readiness, isolation, shutdown and recovery. |
| [Architecture →](architecture/README.md) | [Language →](gsl-examples/README.md) | [Lifecycle →](architecture/README.md) |

<p align="center"><a href="architecture/README.md"><img src="assets/diagrams/architecture.png" width="650" alt="Responsibility diagram: user components, system calls and IPC, kernel and hardware"></a></p>

The technical diagram is labeled in Russian.

---

## Historical engineering milestones

| Stage | Reported result |
| --- | --- |
| 1124 | 42/42 SAFE-09 software positions |
| 1144 | K8: 336 tests, no skips |
| 1155 | 64 guest lifecycle cycles |
| 1162 | 54 targeted checks; SYSTEM publication, orderly shutdown and cold readback |
| 1172 | K8: 518 tests, no skips; four targeted QEMU scenarios and normal terminal |

The results apply to the specified revisions and profiles. Physical hardware qualification, SMP validation and full KERNEL 1.0 acceptance are separate.

[Verification](reports/README.md) · [Milestones](CHANGELOG.md) · [Roadmap](ROADMAP.md)

---

## Collaboration

An independent project by one developer using AI as an engineering tool. Open to technical discussions and commercial proposals.

[Contact through the official website →](https://osguseva.ru)

<sub>Public technical presentation only. Kernel and compiler source code are not distributed here.</sub>
