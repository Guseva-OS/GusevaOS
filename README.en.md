<p align="center"><img src="assets/guseva-keynote.webp" alt="Guseva OS — Independent by design" width="100%"></p>
<p align="center"><a href="README.md">Русская версия</a> · <a href="https://osguseva.ru">Official website</a> · <a href="https://osguseva.ru/diary.html">Development diary</a></p>

<h1 align="center">An operating system, built from its own kernel.</h1>
<p align="center">An independent x86-64 operating system project.<br>A custom kernel, the GSL systems language and component architecture.</p>

---

<h2 align="center">518 / 518</h2>
<p align="center"><strong>Latest reported complete K8 regression · Stage 1172</strong></p>
<table width="100%"><tr><td align="center" width="33%"><h2>42</h2>Compiler</td><td align="center" width="34%"><h2>385</h2>Kernel</td><td align="center" width="33%"><h2>91</h2>Integration</td></tr><tr><td colspan="3" align="center">518 passed · 0 skipped</td></tr></table>
<p align="center"><a href="reports/README.md">Verification results →</a></p>

---

## See it running

<p align="center"><a href="https://osguseva.ru/launch-from-hub.html"><img src="https://osguseva.ru/stage-236-qemu.webp" alt="Historical Guseva OS experimental desktop capture, QEMU stage 236" width="100%"></a></p>

**An actual experimental system capture, not a mockup.** Stage 236 demonstrated desktop → Hub → terminal → restored desktop. It is an early demonstration, not the current build.

[Explore the demonstration →](https://osguseva.ru/launch-from-hub.html)

---

## Three technologies. One architecture.

<table width="100%">
<tr><td width="44%"><img src="assets/kernel.webp" alt="Conceptual illustration of the kernel"></td><td width="56%" valign="middle"><h3>Custom kernel</h3><strong>Explicit capabilities.</strong><p>Memory, scheduling, IPC and resource accounting. Components receive explicitly granted permissions, tracked with their owner and lifetime.</p><a href="architecture/README.md">Architecture →</a></td></tr>
<tr><td valign="middle"><h3>GSL</h3><strong>A systems language of our own.</strong><p>Typed inputs, outputs, actions and conditions describe kernel and service logic. The bootstrap translates to C, followed by Clang and linking. Self-hosting remains a future milestone.</p><a href="gsl-examples/README.md">Language and toolchain →</a></td><td><img src="assets/gsl.webp" alt="Conceptual illustration of GSL translation"></td></tr>
<tr><td><img src="assets/services.webp" alt="Conceptual illustration of system components"></td><td valign="middle"><h3>Component architecture</h3><strong>Separation of responsibilities.</strong><p>Dependency-aware readiness, orderly shutdown, permission revocation and cleanup. Specific failure scenarios are tested separately.</p><a href="architecture/README.md">Component lifecycle →</a></td></tr>
</table>
<sub>Technology artwork is conceptual, not hardware photography or runtime evidence.</sub>

---

## Engineering milestones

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
