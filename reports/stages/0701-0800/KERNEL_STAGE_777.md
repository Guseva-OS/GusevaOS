# Этап 777 — DEV-04: синтетический ITE отказ до публикации QI

Дата: 28 ноября 2026 года  
Предэтапный Office Git snapshot: `b91406c61a4adaedf8837d9f67444a5d6ab5118c`  
Control Center: `DEV-04-660`  
Результат: целевой synthetic-status сценарий PASS; карточка передаётся на проверку. DEV-04 остаётся частичным.

## Цель и реализация

Добавлен отдельный test-only профиль `vtd-context-gsl-ite-guard` (режим 37). Он запускает реальный сгенерированный GSL QI guard, предварительно проверяет, что настоящий VT-d `FSTS.ITE` не установлен, и затем подаёт синтетическое значение `ITE` через отдельную тестовую ячейку. Guard должен остановить выполнение до публикации первого QI-дескриптора.

Профиль сохраняет read-only проверку реального FSTS, использует ту же маску `0x50` (`IQE | ITE`) и подтверждает неизменность всей 4-КиБ QI-очереди и completion word. PCI Bus Master и VT-d translation остаются выключены.

## Доказательства

- `python -m py_compile src/kernel/arch/x86_64/platform_codegen.py tools/host/build_impl.py tools/host/qemu_acceptance.py` — PASS.
- Сборка `python tools/host/build.py --out TEMP/stage777-vtd-ite-guard --iommu-test vtd-context-gsl-ite-guard --platform-case рабочий-стол` — PASS; 9 компонентов, EFI 2 172 928 байт, SHA-256 `976baf5751771a2acc97a72b74ceea44caafa9d4b592922d5ba3d18e6038d9c3`.
- Intel q35/TCG QEMU version not recorded (old qemu=16 was VT-d VER=0x10), 128 МиБ: `python tools/host/qemu_acceptance.py --build TEMP/stage777-vtd-ite-guard --iommu-profile intel --timeout 45` — PASS; fingerprint EFI/образа согласован.
- Машинный отчёт: `gsl_qi_ite_guard.result=PASS_TEST_ONLY_SYNTHETIC_STATUS`; QMP подтвердил 4096 нулевых байт очереди и `completion=0`. Журнал подтвердил `kind=1`, ненулевую базу VT-d и таблицы внутри образа; настоящий `FSTS.ITE` был очищен.
- Полный гостевой журнал и QMP evidence находятся в `TEMP/stage777-vtd-ite-guard/` (`boot.log`, `interactive-report.json`, `iommu-discovery-intel-report.json`, `vtd-gsl-ite-guard-queue.bin`, `vtd-gsl-ite-guard-completion.bin`).
- Перечень изменённых исходников, отчётных файлов, размеров и числа строк: инвентарь этапа 777 (материал в рабочем архиве).

## Границы результата

Это доказывает fail-closed ветвь кода при синтетическом ITE-бите и отсутствие публикации QI-запроса в этом тестовом сценарии. QEMU не создал аппаратный Device-TLB timeout; ATS/Device-TLB инвалидирование и реальное `FSTS.ITE` остаются непроверенными. Этап не закрывает production DMA lifecycle, NIC DMA, физическую приёмку, SMP или K8-регрессию. DEV-04 остаётся частичным.
