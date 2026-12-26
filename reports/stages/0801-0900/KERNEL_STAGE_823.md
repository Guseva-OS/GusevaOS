# Этап 823 — DEV-04: единая политика FSTS для ошибок QI

**Результат:** PASS в Native и Intel q35/TCG headless QEMU. DEV-04 остаётся частичным; карточка `DEV-04-660` продолжена.

## Резерв и цель

- Предэтапный Office Git snapshot: `24c5423f54808d5d260f7ec0230e779932d6d1cd`, ветка `office/backup/stage-snapshots`.
- Сверить проверки FSTS в GSL: QI нельзя считать завершённым, если аппаратный статус содержит IQE, ICE или ITE, даже при совпавших IQH/IQT и completion token.
- Работа выполнена в канонической папке `<локальная папка>`. Dev Shell и графический экран не открывались.

## Реализация

- Во всех шести QI-действиях согласована маска FSTS `0x70`: `dma_qi_снимок_завершён`, `dma_qi_включить_ограниченно`, `dma_qi_выключить_ограниченно`, `dma_qi_ожидать_ограниченно`, `dma_qi_глобальную_инвалидацию_выполнить` и `dma_qi_завершение_проверить` отклоняют IQE bit 4, ICE bit 5 и ITE bit 6.
- Включение/отключение ранее пытались вывести IQE/ITE из маски `0x50` на GSTS. Теперь они читают настоящий FSTS по смещению `0x34` до записи GCMD и повторяют проверку при polling; GSTS по `0x1C` отдельно проверяется только на TES bit 31 и QIES bit 26. Так отказ от любой из IQE/ICE/ITE блокирует GCMD mutation и teardown receipt.
- Native-проверки отдельно подтвердили отказ snapshot/активации при ICE, карантин активного DMA-домена при ICE без completion, а также отказ QI enable/disable при IQE/ICE/ITE до любой записи MMIO: sentinel GCMD и остальная тестовая страница остались без изменений. Существующие IQE-проверка и сценарий восстановления после ошибки сохранены.
- Трактовка регистров сверена с Intel VT-d Architecture Specification, Rev. 5.0, §11.4.7.1: FSTS bit 4 — IQE, bit 5 — ICE, bit 6 — ITE. Биты PPF/PFO не добавлялись в QI-маску: это отдельные статусы fault logging, не эти три ошибки очереди/Device-TLB completion.

## Проверки

- `python -m unittest tests.kernel.test_platform.PlatformTests.test_dma_domain_lifecycle -v` — **PASS**, 1/1.
- `python -m unittest tests.compiler.test_ports -v` — **PASS**, 6/6.
- `python -m py_compile tests/kernel/test_platform.py` — **PASS**.
- Свежий образ Intel q35/TCG `vtd-context-gsl-device-tlb-active-map`: headless QEMU acceptance **PASS**, GUP1 exit=7301, IPC pending=0, observer issues=0; EFI 2 189 824 байта, SHA-256 `4ab7f629f42ac67694b38b26a55832981848e3a2b003c00b920e8056c44375c6`; образ 17 825 792 байта, SHA-256 `1ea7ffed8cfe2a6a075c6fcc25456351ce42dcee28b8c1ff1f05b09e57cb5b3d`.
- Свежий образ `vtd-context-gsl-device-tlb-active-iqe-postpub`: headless QEMU acceptance **PASS**, GUP1 exit=7301, IPC pending=0, observer issues=0; EFI 2 190 848 байт, SHA-256 `2068d9ff99ec18110820cce77c623879d3a94297d1579af26b742952dec5cf7e`; образ SHA-256 `6edf916ffb331b335c10bb557893f36add4cd0a7f93b72f52b2712eecdb4225a`.

## Границы

ICE-отказ проверен отдельными Native-вызовами GSL. QEMU-профили проверили штатную QI транзакцию и регрессию реального IQE, но не эмулировали самостоятельную аппаратную генерацию ICE. Проверка выполнена на одном CPU с эмулируемым Intel VT-d; физическое оборудование, AMD IOMMU, конкурентность SMP, production QI runtime и полная K8-регрессия не подтверждены. Графическая картинка не оценивалась.

## Файлы этапа

Изменены пять существующих файлов (GSL, Native-тесты, CHANGELOG, чек-лист, roadmap); созданы отчёт этапа и Control Center report. Их размеры, строки, диффы и хэши указаны в инвентаре (материал в рабочем архиве).

Источник: [Intel VT-d Architecture Specification, Rev. 5.0](https://cdrdv2-public.intel.com/831418/vt-directed-io-spec.pdf), §11.4.7.1.
