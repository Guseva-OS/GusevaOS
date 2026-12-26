# Этап 738 — UI-09: PCI BDF в сетевом интерфейсе

**Предэтапный Office Git snapshot:** `1f48615fe9fd241b30a6f8a07ff8acd49b6cb870` (`738 — UI-09 привязка PCI network function к device lease`).

## Сделано

- Ранний PCI-сканер записывает функции класса `02h` в отдельную kernel-owned страницу реестра с BDF, vendor/device, subclass, programming interface, revision и command word. Публикация происходит после проверки, что Bus Master выключен; при заполнении таблицы новый NIC не публикуется.
- Ядро передаёт указатель реестра в platform acceptance и сохраняет его в состоянии платформы (`40120/40128`). Если страница недоступна, загрузка продолжается, но syscall 86 не может привязать NIC (fail closed).
- ABI syscall 86 расширен с 32 до 40 байт. Пятый `u64` — BDF. Ядро проверяет целостность реестра и наличие BDF до публикации; интерфейсная запись хранит BDF, а активная функция не может быть привязана повторно. Очистка владельца очищает также BDF.
- Добавлены native-сценарии: корректный реестр, поиск BDF, отказ для поддельного BDF, положительная привязка обнаруженной функции, дубликаты PCI identity, продолжение UDP TX/RX сценариев.

## Проверено

- `python -m unittest tests.kernel.test_network_parser -q` — **69/69 PASS**. Это native harness; тестовый PCI inventory синтетический.
- `python tools/host/build.py --out TEMP/stage738-pci-network-identity` — **success**, EFI 2 074 112 байт, SHA-256 `1bd1ab4d6e4c17c29b24339d0a72d4bd58d791290e721b49337bbf01b6709745`; disk image 17 825 792 байта, SHA-256 `569261bbe2deae45b59ee3cc1222a568a34aa11753c580a3d908a5dc42bc3d11`. Компонентов 9. `boot_test=not run by build.py`.

## Границы результата

Не запускались QEMU/гостевая система, реальная PCI NIC, LAN или тестовый компьютер. Этап не добавляет BAR discovery/mapping, не связывает resource lease с BAR диапазоном конкретного BDF, не назначает IRQ, не включает Bus Master и не реализует DMA/IOVA. Поэтому это проверенный native/EFI шаг архитектуры, а не гостевая приёмка сетевой карты; UI-09 остаётся открытым. Следующая работа — аппаратно безопасно связать PCI BAR resource declaration и device lease с BDF, затем отдельно закрыть IRQ и DMA контракт.

## Изменённые файлы и их объём

Количество строк после внесения изменений; перечень отражает файлы, затронутые этапом 738.

| Файл | Строк | Назначение изменения |
|---|---:|---|
| `src/kernel/core/platform_dma.gsl` | 543 | PCI NIC inventory, проверка и поиск BDF, запись после отключения Bus Master |
| `src/kernel/core/kernel.gsl` | 1790 | Выделение страницы реестра и передача в PCI scan/platform acceptance |
| `src/kernel/core/platform_acceptance.gsl` | 1887 | Сохранение реестра в состоянии платформы |
| `src/kernel/core/platform_runtime.gsl` | 5115 | Проверка BDF в syscall 86; профиль 40 байт |
| `src/kernel/core/platform_network.gsl` | 3041 | Хранение, уникальность и очистка BDF интерфейса |
| `tests/kernel/test_network_parser.py` | 2523 | Native сценарии valid/forged/duplicate BDF и регрессия UDP |
| `docs/sdk/GUSEVA_SYSTEM_ABI.md` | 105 | ABI syscall 86 |
| `docs/architecture/РЕЕСТР_АРХИТЕКТУРНЫХ_РЕШЕНИЙ.md` | 164 | ADR-NET-02 boundary update и ADR-NET-03 |
| `docs/roadmap/KERNEL_ROADMAP.md` | 164 | Актуальная точка и доказательства |
| `docs/roadmap/KERNEL_CHECKLIST.md` | 909 | Актуальная точка и открытые ограничения |
| `CHANGELOG.md` | 4711 | Запись этапа 738 |
| `docs/stages/KERNEL_STAGE_738.md` | обновляется | Этот отчёт |
| `docs/reports/control-center/UI-09-NETWORK-PCI-BDF-BINDING-738.md` | обновляется | Карточка отчёта Control Center |

Сборка и manifest: `TEMP/stage738-pci-network-identity/` (EFI, disk image, `build-report.json`).
