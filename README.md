<p align="center">
  <img src="assets/guseva-keynote.webp" alt="Guseva OS — Independent by design" width="100%">
</p>

<h1 align="center">Guseva OS</h1>
<p align="center"><strong>Own kernel. Own language. Independent architecture.</strong></p>
<p align="center">Собственное ядро. Собственный язык. Самостоятельная архитектура.</p>

<p align="center">
  <a href="https://osguseva.ru">Official website / Сайт</a> ·
  <a href="https://osguseva.ru/diary.html">Development diary / Дневник</a> ·
  <a href="architecture/README.md">Technology / Технологии</a> ·
  <a href="reports/README.md">Test results / Испытания</a>
</p>

---

<h2 align="center">From an idea to a working kernel.</h2>
<p align="center">От идеи до работающего ядра.</p>

<table>
  <tr>
    <td align="center" width="33%"><h1>336/336</h1><strong>K8 regression tests</strong><br><sub>Stage 1144 · no skips</sub></td>
    <td align="center" width="33%"><h1>42/42</h1><strong>SAFE-09 software positions</strong><br><sub>Stage 1124 · hardware separate</sub></td>
    <td align="center" width="33%"><h1>64</h1><strong>Guest lifecycle cycles</strong><br><sub>Stage 1155 · UP/QEMU</sub></td>
  </tr>
</table>

<p align="center"><sub>Reported results for the specified test revisions, not a verdict on all of KERNEL 1.0.</sub></p>

## See it running / Guseva OS в работе

<p align="center">
  <a href="https://osguseva.ru/launch-from-hub.html"><img src="https://osguseva.ru/stage-236-qemu.webp" alt="Guseva OS experimental desktop and Hub, recorded QEMU test" width="100%"></a>
</p>

*Actual QEMU test capture, stage 236, November 2026. A historical demonstration of the experimental desktop, not the current build.*  
*Кадр испытания рабочего стола в QEMU, этап 236. Историческая демонстрация, а не текущая сборка.*

**[Open the demonstration / Смотреть демонстрацию →](https://osguseva.ru/launch-from-hub.html)**

---

## Built from the ground up / Технологическая основа

### 01 · The kernel / Ядро

A custom x86-64 kernel: memory management, scheduling, IPC and resource accounting. System services operate as separate components with explicit permissions.

Собственное ядро управляет памятью, потоками, полномочиями и ресурсами. Системные службы вынесены в отдельные компоненты.

[Explore the architecture / Архитектура →](architecture/README.md)

### 02 · GSL / Собственный язык

A system programming language developed alongside the OS, with its documented bootstrap compilation chain.

GSL — системный язык проекта, на котором описываются механизмы ядра и служб.

[Explore GSL / О языке →](gsl-examples/README.md)

### 03 · Lifecycle / Жизненный цикл

Component readiness, service dependencies, controlled termination and resource cleanup. Reported tests cover specific startup, shutdown and recovery scenarios.

Запуск по готовности зависимостей, согласованное завершение служб и освобождение ресурсов — проверяемые части архитектуры.

[Explore the verified milestones / Результаты →](reports/README.md)

---

<h2 align="center">The next milestone: physical hardware.</h2>
<p align="center">Следующий рубеж — проверка на реальном компьютере.</p>

The project is in active development. Kernel acceptance and physical hardware testing remain separate milestones. Networking, desktop and storage capabilities remain experimental within documented profiles.

Проект развивается одним разработчиком с использованием ИИ как инженерного инструмента. История работ, решения и результаты испытаний публикуются в официальном дневнике.

<p align="center"><strong><a href="https://osguseva.ru/diary.html">Follow the development / Следить за разработкой</a></strong> · <a href="ROADMAP.md">Roadmap</a> · <a href="CHANGELOG.md">Milestones</a></p>

## Collaboration / Сотрудничество

Open to technical discussions, research collaboration and commercial proposals. Contact through the [official website](https://osguseva.ru).

Открыт к техническим обсуждениям и коммерческим предложениям. Связь — через [официальный сайт](https://osguseva.ru).

<sub>Public technical presentation only. Kernel and compiler source code are not publicly distributed. The cover is a brand illustration, not a system screenshot.</sub>

<p align="center">© Guseva OS. All rights reserved.</p>
