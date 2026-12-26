# Этап 909 — DEV-04: повторная QI timeout/quarantine-приёмка после K8 этапа 907

**Дата:** 1 декабря 2026 года  
**Статус:** PASS для целевого Intel q35/TCG профиля с намеренно отсутствующим QI completion. DEV-04 остаётся открытым.  
**Предэтапный Office Git snapshot:** `ba100a5efb496773b367612bc5874865ae530d63`.

## Цель

Повторить на текущих исходниках наиболее важный DEV-04 отказной сценарий: Device-TLB QI не получает completion, активный домен помещается в quarantine, его отображения удерживаются, а teardown и повторная активация запрещаются.

## Проверка

```powershell
python -X utf8 tools/host/build.py --iommu-test vtd-context-gsl-device-tlb-active-timeout --platform-case рабочий-стол --out TEMP/stage909-qi-timeout-current
python -X utf8 tools/host/qemu_acceptance.py --build TEMP/stage909-qi-timeout-current --iommu-profile intel --timeout 120
```

Сборка прошла успешно. QEMU 11.1.0, q35/TCG, 128 MiB, один CPU: host acceptance — PASS; image SHA-256 `b0f1e722b9b3fe080bedf4494a6122808fbb72d890d2d4124341199e6184c9b7`.

## Фактический результат

- QEMU target report: `PASS_TEST_ONLY_WITHHELD_COMPLETION`; IQT намеренно не публиковался, bounded WAIT завершился timeout.
- Активный GSL DMA-домен переведён в quarantine: `domain_status=3`, `quarantine_count=1`, повторная активация запрещена.
- Контекст и IOVA mapping сохранены; teardown не выполнялся; Bus Master для тестового requester выключен.
- PCI lockdown отключил Bus Master у 7 из 7 функций, ошибок readback — 0.
- В том же QEMU boot прошли GUP1 READY/validation/execution, exit `7301`, мышь сообщила событие, первый кадр рабочего стола — 1280×800.

## Граница

Сценарий доказывает текущую software timeout/quarantine ветвь на эмулируемом Intel VT-d. IQT withheld задаётся тестовым профилем; это не физический VT-d ITE/timeout и не физическая NIC/IOMMU приёмка. Код ядра на этом этапе не менялся. DEV-04 и этап 864 остаются незакрытыми до оставшихся физических критериев; SMP вне UP-контракта KERNEL 1.0.

## Артефакты

Сборка, target JSON, QEMU UART, QI trace, PCI lockdown, снимок и полный interactive report: `TEMP/stage909-qi-timeout-current/`.

