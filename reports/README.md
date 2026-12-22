# Selected verification results / Избранные результаты испытаний

Historical results summarized from project reports. They refer only to their corresponding revisions and profiles. This page is not an independent audit or an aggregate acceptance verdict.

| Stage | Profile | Reported outcome |
|---|---|---|
| 1124 | SAFE-09, software acceptance | 42/42 software positions across 8 criteria; hardware qualification remains separate |
| 1144 | K8 regression | 336/336 tests, no skips: 41 compiler, 236 kernel, 59 integration |
| 1155 | Service readiness, UP/QEMU | 64 guest lifecycle cycles; dependency-aware startup |
| 1162 | System storage publication and shutdown, UP/QEMU | 54 targeted checks and two completed QEMU scenarios; persisted package verified after a fresh virtual boot |
| 1163 | User storage and orderly service termination | 48 targeted checks and two QEMU scenarios reported; completed file operations and subsequent termination |
| 1172 | K8 regression and SYS-03, UP/QEMU | 518/518 tests, no skips: 42 compiler, 385 kernel, 91 integration; four targeted QEMU scenarios and normal terminal passed |

## Scope / Границы

- Результат K8 относится к ревизиям этапов 1144 и 1172 соответственно, а не ко всем последующим сборкам.
- Гостевая проверка в виртуальной среде не заменяет физические испытания, проверку SMP и поведения реального накопителя при потере питания.
- В таблице приведены отчётные результаты проекта, а не заново выполненные здесь тесты.

Detailed source: [Guseva OS development diary](https://osguseva.ru/diary.html).
