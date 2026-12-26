# Этап 864 — DMA teardown при активном VT-d

## Progress update — актуальный fail-closed reaper + raw E1000 RX (UPDATE-49)

- Свежая сборка `network-pci-lease` / `vtd-dma-reaper-no-base` и Intel q35/TCG QEMU acceptance прошли: runner exit 0, `platform-report.json: PASS`; образ SHA-256 `04b680b3c6021ec4864aed0d31f4059c5d53e4bf57ed3178e1da47962261bc97`, EFI SHA-256 `abcdfccf94dce8f83f273482481d71c173fcecf1786c28f5502d10405fcd6a6b`.
- Гость подтвердил fail-closed при `QI base=0`, последующее восстановление QI runtime, bounded global QI WAIT и verified-stop cleanup. В том же профиле CPL3 TX завершил 2/2 дескриптора, raw RX принял один 60-байтовый кадр через syscall 90; UI-09 MMIO границы и очистка pin ledger прошли, `faults=0`.
- Исправлен host acceptance fixture: для этого raw RX-профиля подключается socket backend и ожидается NET-889 completion, а не UDP listener. Первый запуск обнаружил рассогласование fixture; после исправления свежая сборка и повторная QEMU-приёмка PASS.
- Предэтапный Office Git snapshot `11bfcaff88de3acd02b6175ef2e9687e567d4e6a`.
- Ограничения не изменились: QEMU TCG/1 CPU не подтверждает физическую NIC/IOMMU, реальные аппаратные VT-d QI ошибки или полную K8-регрессию. Этап 864 и DEV-04 остаются открытыми. Подробный результат: UPDATE-49 (материал в рабочем архиве).

## Progress update — восстановление общего QI runtime после fail-closed reaper (UPDATE-44)

- Свежая сборка `vtd-dma-reaper-no-base` и полный Intel q35/TCG QEMU acceptance прошли: `build_status=success`, `platform-report.json: PASS`, runner exit 0. Предэтапный Office Git snapshot `3255d87ee4995af7dc59f28d6c5fe061d7236093` подтверждён до работы.
- Mode 47 подтвердил fail-closed: при `QI base=0` slot/generation и DMA-domain удержаны; после восстановления базы production reaper выполнил global QI WAIT и очистил owner/domain. Затем syscall 96 повторно опубликовал kernel root, включил QI и translation, commit домена завершился; syscall 95 и UI-09-744/747 прошли.
- Исправлены причины прежнего общего runner FAIL: чтение состояния QI переведено с недостоверного `GCMD.QIE` на `GSTS.QIES`; production syscall 96 оставлен первым владельцем root publication в mode 47/52; после аппаратного сброса `IQH=0` пустой `IQT` проверяется и сбрасывается к 0 до повторной активации. Host parser теперь считает оба освобождаемых owner: reaper test и UI-09.
- EFI SHA-256 `4b5a7098a62cea9c5a834e4561dc1bb572ca6c1db28398dbce15ccc8b57520de`; disk SHA-256 `f5c10230e26e683d0d28baba3606c85999bc8adfcee763ac747fb2e9a96c0860`. Подробные журналы и ограничения — в отчёте UPDATE-44 (материал в рабочем архиве).
- Это ограниченная QEMU kernel-state проверка на 1 CPU. Реальная packet DMA, физическая NIC/IOMMU, аппаратные сбои VT-d и полная K8-регрессия не проверялись; DEV-04 и этап 864 остаются открытыми.

## Progress update — актуальный no-completion timeout и quarantine (UPDATE-43)

- На актуальном дереве свежая Intel q35/TCG QEMU acceptance повторно подтвердила bounded Device-TLB QI WAIT: тестовый профиль намеренно не публиковал IQT, ожидание закончилось, активный GSL-домен перешёл в quarantine (`status=3`), context и IOVA mapping сохранены, teardown не выполнен.
- Повторная активация и сериализация Device-TLB для quarantined-домена отклонены; Bus Master остался выключен. Host acceptance — PASS, образ SHA-256 `66f1b4b2a8dddbcd551e411bf093c9470b73e36127e41c17b3c0ab358660280e`.
- Это гостевая bounded-timeout/retention проверка с намеренно удержанным IQT. Она не доказывает аппаратный `FSTS.ITE`, аппаратное отсутствие completion или физическую VT-d ошибку. Packet DMA, физическая NIC/IOMMU и K8 остаются открытыми. Отчёт UPDATE-43 (материал в рабочем архиве).

## Progress update — CPL3 finalizer и verified-stop QEMU acceptance (UPDATE-42)

- Свежий профиль `vtd-dma-edu-owner-pin-finalize` в Intel q35/TCG QEMU прошёл полный host acceptance PASS на образе SHA-256 `ef98cf7204528351085a041d35710c34ef5abc88162fa2f3eba8f3be87effdc7`; EFI SHA-256 `d8c153b7090c5f64af8735f1eac4a9e8a31c49845fb7aa1eacfd821e8fe4936b`.
- Сквозной CPL3 путь подтвердил syscall 92–96: owner-bound prepare, pin/map, IOVA resolve, activation и unmap. Syscall 95 отклонил forged generation, затем выполнил requester quiesce, точное снятие IOVA и Device-TLB QI WAIT; повторный stale handle отклонён.
- После `p_end → p_reap` production reaper принял verified-stop state, выполнил global QI WAIT, освободил domain и подтвердил пустой pin-ledger. UI-09-744/747 также PASS; `faults=0`.
- Исправлен host acceptance-parser: он не распознавал допустимые строки `verified-stop domain released/handle`, хотя ядро уже завершало очистку. После исправления собран свежий образ и повторён весь runner.
- Packet DMA, аппаратные QI отказные сценарии, физическая NIC/IOMMU и K8 остаются открытыми; это не аппаратная и не SMP-проверка. Отчёт UPDATE-42 (материал в рабочем архиве).

## Progress update — сохранение проверенного stop-proof в reaper (UPDATE-41)

- Статус домена `6` теперь сохраняется при завершении владельца. Reaper проверяет пустой pin-ledger и выполняет global QI WAIT напрямую; при успехе переводит только подтверждённый результат в receipt-state `4`. Отказ оставляет домен и ресурсы закреплёнными. PCIe requester без подтверждённого Transactions Pending по-прежнему fail-closed.
- Для QEMU EDU добавлен acceptance-only stop proof: после передачи kernel helper повторно проверяет Bus Master off и EDU START=0, сверяет owner, generation, BDF `00:04.0` и active state, затем публикует статус `6`. Это тестовый протокол устройства, не универсальный production API драйверов.
- EFI build SUCCESS, SHA-256 образа `c2f8047e305d809599d7a58f51300e468f43f105868f9bfc9b343c9e97a3ed52`. В Intel q35/TCG QEMU целевая цепочка EDU DMA → device stop proof → global QI WAIT → supervisor cleanup → release четырёх PMM-страниц завершилась маркером `DMA ACTIVE PASS`, faults=0.
- Общий `qemu_acceptance.py` затем завершился ошибкой и timeout на независимом `UI-09-747` тесте CPL3 MMIO; весь runner не PASS. Первый native lifecycle запуск выявил два lease-fixture с неверным форматом BDF (compact вместо стандартной PCI identity); после исправления `test_dma_domain_lifecycle` прошёл PASS 1/1, включая lease/PTE, syscall 92, QI и verified-stop.
- Этап 864 и DEV-04 открыты: packet DMA, аппаратные QI refusal/timeout пути, физические NIC/IOMMU и K8-регрессия не закрыты. Подробности: UPDATE-41 (материал в рабочем архиве).
- Отдельный native `test_dma_verified_stop_retention` — PASS 1/1: owner-exit и `p_end` сохраняют state 6 без изменения registry/accounting; тот же сценарий включён в успешный полный native lifecycle target.

## Progress update — production activation syscall 96 и актуальная сборка стенда (UPDATE-40)

- CPL3 путь теперь проходит `prepare → pin/map → IOVA resolve → syscall 96 activation → syscall 95 unmap`. Домен становится `active` только после root publication, global QI WAIT и подтверждённого VT-d TE; PCI Bus Master остаётся выключенным.
- Свежая Intel q35/TCG QEMU acceptance PASS на SHA `efdb86006e29f8dfebe36154dfd5111350350ee900009a96be7e80dde157d973`; no-IOMMU acceptance на том же образе PASS с fail-closed отказом. Подробности и машинные отчёты — UPDATE-40 (материал в рабочем архиве).
- Штатный `TEMP/demo-active` пересобран из текущих исходников: build SUCCESS, 9 компонентов. Это не целевая DMA-приёмка.
- Packet DMA, аппаратные QI refusal/timeout, физическое NIC/IOMMU и K8 остаются открытыми. Этап 864 и DEV-04 не закрыты.

## Progress update — forged-generation handle отклоняется до CPL3 DMA teardown (UPDATE-30)

- CPL3 acceptance перед валидным unmap вызывает syscall 95 с поддельным поколением того же pin index; ядро возвращает IPC_STALE.
- Следующий вызов с настоящим generation-bearing handle успешно останавливает requester, удаляет точный IOVA, подтверждает Device-TLB + QI WAIT и лишь затем снимает pin; повторный вызов возвращает IPC_STALE.
- Свежий Intel q35/TCG образ собран с vtd-dma-edu-owner-pin-finalize; QEMU acceptance PASS. Hashes, UART и машинный отчёт: UPDATE-30 (материал в рабочем архиве).
- Это не packet DMA. Физическая NIC/IOMMU, оставшиеся аппаратные QI failure paths и K8-регрессия открыты; этап 864 не закрыт.

## Progress update — гостевой IQE после Device-TLB publication (UPDATE-29)

- Исправлено владение QI test-последовательностью: профили 27–45 не получают преждевременную общую активацию QI; обычная загрузка не меняется.
- QEMU q35/TCG PASS: построены root/context и RO IOVA; после публикации некорректного Device-TLB descriptor гость получил IQE, карантинировал домен, сохранил mapping/context и пропустил teardown.
- Регистры: GSTS `0xc4000000`, IQH `0x30`, IQT `0x50`, FSTS `0x10`; подробности и SHA-256 — в UPDATE-29 (материал в рабочем архиве).
- Это подрезультат QEMU, не физическая NIC/DMA-проверка. Packet DMA, оставшиеся аппаратные отказные пути и K8 открыты; этап 864 не закрыт.

## Progress update — CPL3 DMA unmap с QI WAIT (UPDATE-28)

- Реализован syscall 95 с точной проверкой владельца, lease, generation-bearing pin handle, BDF, IOVA и прав; requester отключается и подтверждает отсутствие ожидающих транзакций до unmap.
- После точного unmap выполняются Device-TLB invalidation и QI WAIT; pin снимается только после успешного WAIT. Повторные resolve/unmap по stale handle получают `IPC_STALE`.
- Intel q35/TCG build и acceptance PASS; no-IOMMU build и acceptance PASS с fail-closed запретом DMA. Hashes и команды приведены в отчёте UPDATE-28 (материал в рабочем архиве).
- Ограничения: тестовая модель однопроцессорная; реальная packet DMA, аппаратные QI refusal/timeout, физическое NIC/IOMMU и K8-регрессия открыты. Этап 864 остаётся в работе.
- Отдельно предоставленный журнал IRQ-08 подтверждает чтение PS/2-статуса/байтов и ACK в собственном сценарии, но не является доказательством syscall 95 или сквозной доставки клика до приложения.


## Progress update — CPL3 DMA pin/map и свежая сборка демо (UPDATE-27)

- Production mapper принимает PMM root ownership marker, но отклоняет зарезервированные биты и неправильный root до мутации PT; runtime теперь передаёт правильный DMA domain registry.
- Reaper требует нулевой счётчик DMA pins до очистки owner ledger. Acceptance проверяет этот инвариант.
- Native targeted mapping test PASS (1/1). Intel q35/TCG guest acceptance PASS: CPL3 syscall 93 pin/map и syscall 94 IOVA resolve; reaper освободил prepared domain и подтвердил пустой pin ledger. QEMU без IOMMU PASS с fail-closed отказом.
- `TEMP/demo-active` пересобран в профиль рабочего стола, build success. EFI SHA-256 `932d7343028b7cef2cc8775d87a96fda921a31fe94f4cd31d4a9cc48f1a196dd`.
- Явный CPL3 unmap, полный QI-gated CPL3 teardown, реальная packet DMA, аппаратные QI refusal/timeout, физическое NIC и K8 открыты. Этап 864 и DEV-04 остаются в работе.
- Подробности: UPDATE-27 (материал в рабочем архиве); машинные журналы: `work/stage864-update38-qemu*.log`; snapshot этапа: `0a24203b11781a5fbd1dedbade7401a4633ae484`.

## Progress update — гостевой syscall 92 и owner cleanup (UPDATE-26)

- Исправлен `p_reap`: подготовленный DMA-домен живого компонента больше не очищается на проходе планировщика; owner cleanup запускается только при завершении компонента. Перед PMM release проверяется и отвязывается точная VT-d context-запись; при несоответствии страницы удерживаются.
- Native `test_dma_domain_lifecycle` PASS. EFI build SUCCESS: EFI SHA-256 `8caba5bb1d870b6f96216d2065a2092f65e3186a020f04e3a8e0c2b04e117b21`, disk SHA-256 `56b91bbedcc41bdd47ae02526beff78568ed1a35a0abf92b009c52b81b662a5b`.
- Intel q35/TCG QEMU: два CPL3 вызова syscall 92 того же владельца/lease вернули `0`; после выхода владельца reaper освободил его domain handle один раз; faults=0. Без IOMMU обе попытки корректно вернули `IPC_DENIED`, домен не создан. Оба профиля acceptance PASS.
- CPL3 DMA buffer allocate/map/unmap, успешный реальный packet DMA, аппаратные QI refusal/timeout, физическое устройство и K8 остаются открытыми. Этап 864 и DEV-04 не закрыты.
- Отчёт: UPDATE-26 (материал в рабочем архиве); результаты: `work/stage864-update32-qemu*.log`; предэтапный snapshot: `0a24203b11781a5fbd1dedbade7401a4633ae484`.

## Progress update — production DMA lease preparation (UPDATE-25)

- Устранена коллизия VT-d root/context descriptors с DMA registry counters: descriptors лежат в зарезервированных полях PMM manager `+262144/+262152`, вне первых 262144 байт PMM metadata.
- Syscall 92 выводит PMM manager/registry из kernel state и использует root/context закреплённого PMM manager; lease ownership проверяется до подготовки. Native lifecycle PASS (1/1), включая idempotence, malformed/unauthorized отказ, exhaustion rollback и учёт registry/PMM.
- EFI build SUCCESS (`platform_count=3`), EFI SHA-256 `550896e58d354f184bd625564edbbaefb35004ab61d87bc9814b378887bddee7`, образ SHA-256 `df137facfd71d17184f2a216af98ceb2008815c63ab7bb245224117c4acf5fb6`.
- Headless q35/TCG acceptance PASS для профиля PCI lease, но syscall 92 не исполнялся: гостевой IOMMU runtime отсутствует и DMA оставался выключен. Гостевая приёмка syscall 92, сквозной CPL3 DMA API, аппаратные отказы и K8 открыты. Этап 864/DEV-04 остаётся в работе.
- Отчёт: UPDATE-25 (материал в рабочем архиве). Предэтапный snapshot: `0a24203b11781a5fbd1dedbade7401a4633ae484`.


## Progress update — PMM metadata alias refusal (UPDATE-24)

- `dma_домен_рабочую_область_из_pmm_создать` теперь до выделения кадров проверяет границы метаданных PMM и отклоняет VT-d root/context page, пересекающую 262144-байтовую область allocator.
- `test_dma_domain_lifecycle` PASS (20.116 с): тест размещает PMM metadata ниже 4 ГиБ, передаёт её как root table и инъектирует отказ возврата кадра. Отказ происходит без изменения PMM или DMA registry; предыдущие partial rollback/retry и QI-gated cleanup тоже PASS.
- EFI build SUCCESS, `platform_count=9`; EFI SHA-256 `f531b9215895b5b950202acb12614ae1895c66f0a44e20f7836dc51844d793a3`; disk image SHA-256 `f8d453363745fc27bf77b752c19d732279b8a93db8ece8fb1c57cd339e06c0cb`. Каталог: `TEMP/dma-workspace-864-update24`.
- QEMU для alias-отказа не запускался: workspace helper ещё не связан с production runtime lease path. CPL3 DMA API, аппаратные отказные ветви и K8 остаются открытыми; этап 864 и DEV-04 не закрыты.
- Отчёт: UPDATE-24 (материал в рабочем архиве). Предэтапный snapshot этапа 864: `0a24203b11781a5fbd1dedbade7401a4633ae484`.

## Progress update — rollback PMM workspace при отказе контекста (UPDATE-23)

- Если `dma_домен_контекст_построить` отклоняет shared root/context entry после выделения шести PMM-страниц, helper теперь вызывает owner-bound workspace cleanup.
- При успешном возврате очищаются все шесть кадров и ownership marker; если PMM отказывает, progress bitmap и marker остаются для безопасного повтора.
- `test_dma_domain_lifecycle` PASS: конфликтующая root entry отклонена; injected PMM refusal оставил bitmap `62`; пять кадров вернулись сразу, повторная очистка вернула шестой. Root entry сохранена. `test_common_objects_and_devices` PASS.
- EFI build SUCCESS (`platform_count=9`), EFI SHA-256 `14829704c3d1c187715c335d7d3d8e10c9fd4a2cef477913a57886813db35a30`; образ SHA-256 `9b063ffd393b2f3a011159937c069450efc36014d50ab1ab7696203bf342c3f3`. Выход — `TEMP/dma-workspace-864-update23`.
- QEMU нового helper не запускался: production runtime lease path пока не вызывает workspace allocator. Гостевой production caller, CPL3 DMA ABI и K8 остаются открыты.
- Отчёт: UPDATE-23 (материал в рабочем архиве).

## Progress update — PMM-backed per-domain table workspace (UPDATE-22)

- Добавлен kernel-internal primitive выделения непрерывного набора из шести PMM-страниц ниже 4 ГиБ для per-domain PDPT/directory/PT pool/bitmap. Корневая и context таблицы передаются явно; код больше не принимает счётчики реестра по смещениям 40/48 за адреса VT-d таблиц.
- Перед выделением проверяются владелец, поколение дескриптора, пустые поля домена и выравнивание/диапазон root/context. Отказ по невыровненному root проверен без изменения PMM и DMA registry. Публикация workspace ownership выполняется до построения контекста, чтобы reap мог безопасно повторить очистку после отказа.
- После status-4 receipt действие detach очищает опубликованные root/context pointers; только затем workspace cleanup возвращает шесть принадлежащих ядру кадров и очищает маркеры записи.
- `python -X utf8 -m unittest tests.kernel.test_platform.PlatformTests.test_dma_domain_lifecycle` — PASS; `test_common_objects_and_devices` — PASS. Новая workspace-ветка проверена native harness; receipt в ней синтетически задан и не доказывает аппаратный QI.
- EFI build `TEMP/dma-workspace-864-update22` — success: EFI SHA-256 `ef3f74a681d8d5bab45b6bc307f635d785a3aa1a421f7665b4373775a2162367`; disk image SHA-256 `35fe06a68bfa8db9db1a21ae145ad448eb9632cab37a780e8a2cd613c31d2f46`. QEMU для нового workspace-пути не запускался.
- Обновлена подпись IRQ-08: `IOAPIC mask readback matched` отображает булеву проверку совпадения записи с readback, а не само значение mask bit.
- Нет production caller, связанного с живой device lease; CPL3 DMA allocation/map/unmap ABI, гостевая приёмка нового пути, аппаратные отказные ветви и K8 остаются открыты. Этап 864 и DEV-04 не закрыты.
- Отчёт: UPDATE-22 (материал в рабочем архиве). Предэтапный snapshot этапа 864 остаётся `0a24203b11781a5fbd1dedbade7401a4633ae484`.

## Progress update — production VT-d table provisioning (UPDATE-21)

Добавлен kernel-owned PMM allocator для двух persistent VT-d root/context pages. Он резервирует разные страницы ниже 4 ГиБ, полностью обнуляет их, сохраняет адреса в DMA registry header и отклоняет повторную инициализацию. При частичном отказе возвращает выделенное в PMM; штатный boot вызывает его после загрузки UEFI memory map и только при валидном Intel VT-d base. Ошибка переводит VT-d путь в fail-closed. Приёмка подтверждает таблицы, но requester context не публикуется и VT-d translation не включается.

- `test_dma_domain_lifecycle` — PASS, включая нехватку второй страницы и rollback; `test_common_objects_and_devices` — PASS.
- EFI build и полный Intel q35/TCG QEMU acceptance — PASS. UART подтвердил root `1110016`, context `1114112`, requesters closed; UI-09 746/747 и предыдущий DMA finalizer сохранили PASS.
- Публичный CPL3 DMA API, создание контекста по runtime lease, production IOVA/PT pool, аппаратные отказные ветви и K8 остаются открытыми; этап не закрыт.
- Отчёт: production VT-d table provisioning (материал в рабочем архиве).

## Progress update — production domain provisioning audit (UPDATE-20)

Проверка штатного `kernel_entry` подтвердила, что при обычной загрузке создаётся только пустой kernel-owned DMA registry; VT-d root/context tables и requester context сейчас создаются в тестовых режимах 25–45 из переданных acceptance-адресов. Runtime pin/map/unmap helpers поэтому ещё не образуют доступный приложению путь. ABI 86–91 не содержит DMA buffer syscall: 91 ограничен чтением MMIO32. Следующий кодовый шаг — production-only PMM-backed domain/table provisioning, привязанный ядром к живой device lease, с requester закрытым до успешной аппаратной инициализации. До этого добавлять CPL3 DMA syscall преждевременно.

- Проверены `kernel.gsl`, `platform_dma.gsl`, `platform_runtime.gsl` и текущие ABI 86–91.
- UPDATE-20 — source audit; код, сборка и тесты не менялись.
- Этап 864 и DEV-04 остаются в работе; отчёт: production DMA domain provisioning audit (материал в рабочем архиве).

**Статус: в работе.** Устранена зависимость owner-bound QI teardown от выключенного Translation Enable; добавлен PCIe requester quiesce helper и lease-bound resolver. Публичный CPL3 DMA-buffer API и безопасная сквозная unmap-транзакция ещё не реализованы, поэтому DEV-04 и этап 864 не закрыты.

## Предэтапная точка

До изменений отправлена резервная точка в Office Git: `0a24203b11781a5fbd1dedbade7401a4633ae484` (`backup/stage-snapshots`). Команда: `python tools/host/stage_backup.py "864 — lease-bound CPL3 DMA buffer API"`.

## Что изменено

- QI runtime activation теперь требует выключенный QIES, чистые fault bits и пустое кольцо, но допускает уже включённый VT-d TE.
- QI enable и bounded WAIT больше не ошибочно требуют TES=0; QI completion принимается при активной трансляции.
- Сквозной EDU owner acceptance оставляет TE/QIES включёнными после отключения Bus Master и до завершения `p_end → p_reap`.
- Проверка после reap подтверждает, что TE/QIES сохранились, FSTS чист, домен удалён, поколение компонента сменилось и четыре PMM-страницы освобождены.
- Отрицательная ветка защиты также проверяет quarantine и очистку при активном TE.

Основание для режима: Intel VT-d Architecture Specification, раздел 6.5.2, указывает, что обработка QI не зависит от статуса TES/IRES: [Intel VT-d Architecture Specification](https://cdrdv2-public.intel.com/774206/vt-directed-io-spec%20.pdf).

## Проверки

- `python -m unittest tests.kernel.test_platform.PlatformTests.test_common_objects_and_devices` — PASS; нативная проверка QI activation, активного TE, fault preflight и fail-closed состояния.
- Сборка `vtd-dma-edu-owner-active` — PASS.
- Headless Intel q35/TCG QEMU — PASS: DMA transfer, Bus Master off, TE/QIES active through production `p_end → p_reap`, аппаратный QI WAIT и освобождение всех четырёх страниц. EFI SHA-256: `20456537A028CF8E07E7BFB9A5F1AA20053957B3E3EB00F5ED6C36DAE1CFB420`.
- Сборка `vtd-dma-edu-owner-protection` — PASS.
- Headless Intel q35/TCG QEMU — PASS: owner-bound read-only fault, quarantine, production QI teardown при активном TE и освобождение страниц. EFI SHA-256: `3E3039595F27D91CDD621019E3E31ACF027FC6E0726CD84672DC7D8EDCCF9177`.
- Графический демостенд и интерактивный экран не запускались.

## Что остаётся в этом этапе

Проверенная работа QI и PCIe quiesce — необходимая основа, но не завершение задачи. Нужно реализовать сам CPL3 DMA buffer contract: kernel-owned allocation/pinning, связь буфера с device lease и DMA domain, проверку IOVA/прав, безопасный порядок unmap с подтверждённым QI до освобождения pin, syscalls и сквозной CPL3/QEMU сценарий. Нельзя принимать физический адрес от приложения или полагаться на его утверждение об остановке устройства.

## Progress update — CPL3 DMA pin ledger lifecycle

Продолжена реализация kernel-owned защиты страниц под DMA. Сами CPL3 allocate/map/unmap syscall ещё не предоставлены; поэтому этап и DEV-04 остаются открытыми.

- Добавлен 4-КиБ реестр закреплённых DMA-страниц с opaque generation handle, проверкой адресов/прав, отказом от повторного owner VA и lease+IOVA. Проверка реестра сверяет каждую запись, уникальность и фактический счётчик; повреждённые данные закрываются fail-closed.
- `p_memory_release` отказывает для DMA-закреплённой VA/физической страницы и сохраняет mapping и quota.
- `p_reap` удерживает pin ledger при незавершённом QI; после подтверждённого owner teardown очищает записи, зануляет всю страницу и только затем возвращает её PMM. При отказе PMM реестр повторно инициализируется и reap остаётся повторяемым.
- Тестовая линковка GSL harness переведена на response file; это сняло Windows `CreateProcess` ограничение длины командной строки.

### Проверки этого обновления

- `python -m unittest tests.kernel.test_platform.PlatformTests.test_dma_domain_lifecycle` — PASS: DMA domains, multi-requester isolation и pin-ledger integrity/duplicates/capacity/owner cleanup.
- `python -m unittest tests.kernel.test_platform.PlatformTests.test_common_objects_and_devices` — PASS: общая матрица платформы; lazy allocator, повторное использование реестра, отказ при исчерпании PMM/повреждённом реестре, pin release guard; `p_reap` сохраняет ledger без QI, а после matching WAIT очищает/зануляет и возвращает страницу PMM. Lease→domain helper проходит также в общей сборке harness.
- `python -m unittest tests.kernel.test_platform.PlatformTests.test_dma_domain_lifecycle` — PASS после добавления allocator, owner+BDF resolver и lease→domain helper; wrong owner/authority, stale и revoked lease, bad BAR, missing registry, карантин, повреждённый реестр и новое поколение после reuse проверены.
- Эти изменения пока подтверждены native Windows harness; свежую EFI/QEMU-проверку новых pin-ledger путей ещё предстоит сделать. Старые этапы 864 QEMU-проверок QI остаются подтверждением отдельной части.
- GUI/демостенд не запускались.

### Что осталось

Интегрировать ledger allocation в реальный kernel-side CPL3 DMA API; связать handle с проверенными device lease, активным доменом, валидированными CPL3 PTE и IOVA; реализовать map/unmap с аппаратно подтверждённым QI до снятия pin; добавить syscalls и сквозную CPL3/QEMU-приёмку.

Последний отчёт Control Center: lease-bound DMA PTE resolver (материал в рабочем архиве).

## Progress update — lease-bound CPL3 page validation

Добавлен `dma_кадр_пользователя_по_аренде_найти`: он связывает действующую caller-owned PCI lease с активным owner-bound DMA-доменом, затем проверяет кадр по reverse map и PTE. Для обеих DMA-направленностей требуется NX; запись устройством также требует RW. CPL3 не передаёт BDF, дескриптор домена или физический адрес.

- `python -m unittest tests.kernel.test_platform.PlatformTests.test_dma_domain_lifecycle` — PASS: живые lease и RW+NX отображение разрешены; чужой владелец, stale lease, RO для записи устройством и executable page отклонены.
- Проверка нативная. Helper ещё не подключён к syscall и не проверен в EFI/QEMU; этап остаётся открытым. GUI/демостенд не запускался.
- Отчёт Control Center: lease-bound DMA PTE resolver (материал в рабочем архиве).

## Файлы прогресса и текущая длина

- `src/kernel/core/platform_dma.gsl` — 3439 строк.
- `src/kernel/core/platform_runtime.gsl` — 5269 строк.
- `tests/kernel/test_platform.py` — 2793 строк.
- `docs/reports/control-center/DEV-04-DMA-PIN-LEDGER-864-UPDATE-3.md` — 64 строки.
- `docs/reports/control-center/DEV-04-DMA-PTE-LEASE-864-UPDATE-4.md` — 30 строк.

## Progress update — lease-bound CPL3 pin transaction

Добавлен внутренний `dma_страницу_закрепить_по_аренде`: действие разрешает активную owner-bound PCI lease/domain, проверяет CPL3-страницу по reverse map и PTE/NX (RW при записи устройством) и только затем закрепляет кадр в kernel-owned ledger. Возвращается opaque generation handle; физический кадр не выдаётся вызывающему.

- `python -m unittest tests.kernel.test_platform.PlatformTests.test_dma_domain_lifecycle` — PASS: pin для валидных lease/PTE, opaque handle и fail-closed отказ от дубликата без изменения ledger.
- Это native Windows/GSL harness. Новый путь пока не является публичным syscall, не создаёт IOVA mapping и не проверен EFI/QEMU; аппаратный QI до unpin и публичный CPL3 ABI остаются незавершёнными.
- Графический стенд не открывался.
- Отчёт: lease-bound CPL3 pin transaction (материал в рабочем архиве).

## Актуальные размеры файлов

- `src/kernel/core/platform_runtime.gsl` — 5273 строки.
- `tests/kernel/test_platform.py` — 2785 строк.
- `docs/stages/KERNEL_STAGE_864.md` — 58 строк.
- `docs/reports/control-center/DEV-04-DMA-PIN-LEASE-864-UPDATE-5.md` — 18 строк.

## Progress update — runtime ledger allocation

`dma_страницу_закрепить_владельцу` подключает validate+pin к runtime lifecycle: через `dma_буфер_реестр_получить_или_создать` получает или создаёт per-component ledger из PMM, сохраняет pointer только в kernel-owned process record и лишь затем выполняет lease/domain/PTE/NX validation и pin. CPL3 не задаёт и не узнаёт адрес ledger.

- `python -m unittest tests.kernel.test_platform.PlatformTests.test_dma_domain_lifecycle` — PASS: native harness проверил PMM allocation, сохранение ledger pointer, opaque pin handle и fail-closed duplicate.
- Публичный syscall ABI, IOVA/PT mapping, unmap с аппаратным QI WAIT и EFI/QEMU CPL3-приёмка остаются открытыми.
- GUI не запускался. Отчёт: runtime DMA pin-ledger allocation (материал в рабочем архиве).

## Текущие размеры файлов

- `src/kernel/core/platform_runtime.gsl` — 5289 строк.
- `tests/kernel/test_platform.py` — 2804 строки.
- `docs/stages/KERNEL_STAGE_864.md` — 76 строк.
- `docs/reports/control-center/DEV-04-DMA-RUNTIME-LEDGER-864-UPDATE-6.md` — 17 строк.
- `docs/reports/control-center/DEV-04-DMA-UNMAP-QI-ORDER-864-UPDATE-7.md` — 12 строк.

## Progress update — QI/unmap ordering audit

Сверен контракт существующих функций: page unmap разрешён только в карантине домена, а Device-TLB + WAIT helper принимает активный домен. Owner teardown отдельно получает аппаратный global QI WAIT и только после успешной квитанции разрешает очистку и освобождение pin-ledger. Поэтому эти действия нельзя напрямую объединить в текущем порядке.

- Подтверждены места реализации: `platform_dma.gsl:1265`, `1296`, `2396`, `3122`; owner pin cleanup выполняется в `platform_runtime.gsl` внутри `p_reap` после domain/network cleanup.
- Boot-time `pci_запретить_bus_master` выключает Bus Master глобальным проходом, а остановка EDU реализована только в acceptance-профиле. Универсального lease-bound runtime quiesce и проверки PCIe transactions pending пока нет.
- Требование для продолжения: подтвердить per-lease quiesce requester и отсутствие незавершённых транзакций до изменения PTE, выполнить QI invalidation + WAIT после изменения и удерживать pin при любом отказе.
- Это code-path аудит, не готовая функция unmap. Публичный syscall и EFI/QEMU остаются открытыми; GUI не запускался.
- Отчёт: DMA unmap/QI ordering audit (материал в рабочем архиве).

Указана длина каждого файла целиком, а не количество добавленных строк.

## Progress update — PCIe requester quiesce

Добавлен `pci_dma_requester_quiesce`: он выключает и проверяет PCI Bus Master, проверяет PCI capability list, bounded-walk находит PCI Express capability и ждёт очистки Transactions Pending. `dma_аренду_requester_quiesce` связывает вызов с BDF живой lease и активным owner-bound доменом; CPL3 не передаёт BDF. Conventional PCI без PCIe capability и malformed capability fail closed. Неподтверждённый вызов для EDU из QEMU acceptance удалён: EDU остаётся на отдельном device-specific stop proof.

- `python -X utf8 -m unittest tests.kernel.test_platform.PlatformTests.test_dma_requester_quiesce_pcie_config tests.kernel.test_platform.PlatformTests.test_dma_domain_lifecycle` — PASS, 2/2. Проверены PCIe capability, Bus Master, pending/timeout, отсутствующая и неверная capability, BDF bounds и runtime lease → kernel-owned BDF → quiesce; чужая/отозванная lease отказала до PCI I/O.
- EFI build `TEMP/stage864-dma-quiesce` и headless Intel QEMU acceptance — PASS. QEMU image проверил загрузку и прежний network lease/EDU сценарий; новый quiesce helper на гостевой PCIe-функции **не вызывался**.
- Runtime unmap всё ещё не может напрямую соединить quarantine-only PTE removal и active-domain Device-TLB WAIT. Требуется явный переходный статус/транзакция; pin остаётся удержанным при любом неразрешённом исходе. Conventional PCI требует device-specific остановки.
- Dev Shell/GUI не запускались. Подробности и ограничения: PCIe requester quiesce, UPDATE-8 (материал в рабочем архиве).


## Progress update — guest PCIe requester quiesce (UPDATE-9)

- Изолированный `vtd-pcie-requester-quiesce` загрузился в headless Intel q35/TCG QEMU и выполнил GSL quiesce helper для PCIe VirtIO `01:00.0`. Гостевой UART подтвердил отключённый Bus Master и очищенный Transactions Pending; итоговый QEMU host acceptance PASS.
- EFI SHA-256 `fe53f34ca896c6a92c807387d2dd87d77946542f5658ed52ac84edbf06bd5b87`; QEMU image SHA-256 `e73afe32aad1552ac0282a480514a7fddf78bf6e911c64dff758f637e3943b3c`.
- Этот профиль выходит по целевому UART-маркеру и не является проверкой мыши/готовности рабочего стола. GUI не запускался. Он также не проверяет lease wrapper в госте, DMA map/unmap, PTE mutation, QI WAIT перед unpin или CPL3 API. Этап 864 и DEV-04 остаются в работе.
- Отчёт Control Center UPDATE-9 (материал в рабочем архиве); машинный отчёт: `TEMP/stage864-pcie-quiesce-isolated/pci-requester-quiesce-report.json`. Предэтапный snapshot остаётся `0a24203b11781a5fbd1dedbade7401a4633ae484`.

## Progress update — аудит порядка состояний DMA API (UPDATE-10)

Сверены входные состояния публично предполагаемой цепочки с текущими GSL precondition:

- `dma_страницу_закрепить_по_аренде` разрешает страницу только через `dma_домен_по_аренде_устройства_найти`, который требует активный domain status `2`.
- `dma_страницу_отобразить_по_аренде` разрешает отображение только при status `1`.
- `dma_страницу_отвязать_по_аренде` снимает PTE только при status `3` (quarantine).
- `dma_qi_device_tlb_wait_выполнить` публикует Device-TLB + WAIT только при status `2`; нижний verifier распознаёт status `2`, `3` и `5`, но это не снимает верхний запрет executor.

Следовательно, текущий набор helper-ов не образует допустимую цепочку pin → map → unmap → QI WAIT. Обход через передачу статуса, физического кадра или BDF приложением недопустим. Следующая реализация должна ввести явное kernel-owned состояние подтверждённого quiesce, запретить новые операции устройства до успешного QI и определить повторяемый отказ с сохранением pin. Конкретный переход ещё не реализован.

- Изменение кода и тестов в UPDATE-10 не выполнялось; это аудит precondition по исходникам, не PASS реализации.
- Этап 864 и DEV-04 остаются в работе. Предэтапный Office Git snapshot: `0a24203b11781a5fbd1dedbade7401a4633ae484`.
- Отчёт аудита UPDATE-10 (материал в рабочем архиве).

## Progress update — lease-bound quiesced transition (UPDATE-11)

Native-приёмка подтвердила, что owner-bound домен переходит из active в `quiesced` только после проверки PCI Bus Master off и очищенного Transactions Pending. Таймаут оставляет active status и счётчик без изменения; успешный stop снимает active accounting. Совпавший Device-TLB WAIT на quiesced-домене подтверждает только эту операцию и не создаёт квитанцию полного teardown. При несовпадении состояние остаётся закрытым для повторной проверки.

- `python -X utf8 -m unittest tests.kernel.test_platform.PlatformTests.test_dma_domain_lifecycle` — PASS; `tests.kernel.test_platform.PlatformTests.test_common_objects_and_devices` — PASS.
- Гостевой профиль UPDATE-9 проверял прямой PCIe helper. Вызов lease-bound wrapper, полный порядок `stop → unmap → QI WAIT → unpin`, CPL3 DMA API и K8 остаются открытыми. Этап 864 и DEV-04 не закрыты.
- Отчёт UPDATE-11 (материал в рабочем архиве). Предэтапный snapshot: `0a24203b11781a5fbd1dedbade7401a4633ae484`.

## Progress update — pin подготовленного домена (UPDATE-12)

Pin теперь lease-bound и разрешён только при DMA-домене в состоянии `1` (prepared). Kernel проверяет owner/BDF по живой аренде и CPL3 VA/PTE/NX, после чего сохраняет opaque pin handle до активации requester. Active-only lookup сохранён отдельно и продолжает требовать status `2`.

- `python -X utf8 -m unittest tests.kernel.test_platform.PlatformTests.test_dma_domain_lifecycle` — PASS; проверен pin в prepared state до activation, отсутствие побочного изменения статуса, отказ для запрещённых lifecycle состояний.
- `python -X utf8 -m unittest tests.kernel.test_platform.PlatformTests.test_common_objects_and_devices` — PASS, включая QI/reaper lifecycle.
- Guest QEMU для нового пути не запускался. Связь opaque handle с map, атомарный teardown `quiesce → unmap → QI WAIT → unpin`, CPL3 ABI и K8 остаются открытыми; этап не принят.
- Отчёт UPDATE-12 (материал в рабочем архиве). Предэтапный snapshot: `0a24203b11781a5fbd1dedbade7401a4633ae484`.

## Progress update — map по opaque pin handle (UPDATE-13)

- Добавлен kernel runtime wrapper, который отображает DMA кадр только по валидному opaque pin handle и lease в prepared domain. Resolver сверяет generation, owner, lease, domain, IOVA и права; при несовпадении не меняет IOVA tables.
- Отказ map до pin не создаёт пустой ledger. Native tests проверяют точное отображение сохранённого кадра, stale generation, иной IOVA, чрезмерные права и неизменность таблиц при отказе.
- `test_dma_domain_lifecycle` — PASS; `test_common_objects_and_devices` — PASS, 1/1 за 19.350 с. EFI/QEMU нового wrapper не запускался.
- Полный `pin → map → activate → quiesce → unmap → QI WAIT → unpin`, CPL3 DMA ABI, гостевая приёмка и K8 остаются открытыми; этап 864 и DEV-04 не закрыты.
- Отчёт UPDATE-13 (материал в рабочем архиве). Предэтапный snapshot: `0a24203b11781a5fbd1dedbade7401a4633ae484`.

## Progress update — unmap по opaque pin handle (UPDATE-14)

- Добавлены проверка domain token из pin ledger и runtime unmap wrapper по точному opaque handle. Удаление доступно только при domain `status 6`; PTE сверяется по физическому кадру и правам до очистки.
- Native test подтвердил отказ без изменения таблиц для prepared state, foreign owner, другого IOVA, rights и подменённого физического кадра; успешный unmap очищает только нужный leaf и оставляет pin удержанным до QI WAIT.
- `test_dma_domain_lifecycle` — PASS, 1/1 за 19.559 с; `test_common_objects_and_devices` — PASS, 1/1 за 19.377 с.
- Fixture напрямую выставляет `status 6`; она не подтверждает фактический requester stop или аппаратный QI WAIT. Гостевой wrapper, kernel-owned QI receipt, индивидуальный unpin, CPL3 ABI и K8 остаются открытыми.
- Отчёт UPDATE-14 (материал в рабочем архиве). Предэтапный snapshot: `0a24203b11781a5fbd1dedbade7401a4633ae484`.

## Progress update — kernel-owned QI receipt and individual unpin (UPDATE-15)

- Записи pin-ledger теперь проходят ограниченный lifecycle: базовые права `5/7` сочетаются только с одним состоянием `mapped`, `WAIT pending` или `WAIT receipt`. Resolver по-прежнему сопоставляет базовые права и все generation-bound поля.
- Добавлен kernel-side финализатор `dma_страницу_открепить_по_qi_квитанции`: до QI он повторно требует owner-bound domain status `6`, состояние `WAIT pending`, подготовленные QI buffers/base и совпадение handle generation, owner, IOVA и прав. Он выполняет Device-TLB invalidation + WAIT; только фактический успех ставит receipt bit, после чего helper снимает именно запись этого handle и уменьшает active pin count.
- Отказ, timeout и аппаратная ошибка не освобождают pin. Ошибочный active count также не может уйти в underflow. QI failure/quarantine оставляет запись закреплённой; recovery такого карантина в этом обновлении не добавлялся.
- Native GSL harness `test_dma_domain_lifecycle` — PASS 1/1 после финальной правки; `test_common_objects_and_devices` — PASS 1/1 до последней добавленной проверки status 6. Native тест проверяет mapped/unmapped lifecycle bits, отказ без receipt, отказ чужому владельцу/устаревшему поколению и освобождение после синтетически выставленного kernel receipt bit. Это не исполнение QI финализатора и не доказательство аппаратного WAIT.
- QEMU/EFI и CPL3 ABI для нового финализатора не проверялись. Полная цепочка `activate → requester quiesce → exact unmap → Device-TLB + WAIT → per-handle unpin`, пользовательский API и K8 остаются открытыми; этап 864 и DEV-04 не закрыты. Графический стенд не запускался.
- Предэтапный Office Git snapshot остаётся `0a24203b11781a5fbd1dedbade7401a4633ae484`; новый этап не начинался.
- Отчёт: UPDATE-15 (материал в рабочем архиве).

## Progress update — отказные gates QI финализатора (UPDATE-16)

- Native `test_dma_domain_lifecycle` вызывает новый runtime финализатор после unmap и подтверждает отказ при активном requester status 2 до MMIO, а также отказ при status 6 без готового persistent QI runtime. В обоих случаях pin-ledger остаётся неизменным, IOVA leaf остаётся снятым.
- `python -X utf8 -m unittest tests.kernel.test_platform.PlatformTests.test_dma_domain_lifecycle` — PASS, 1/1 за 19.578 с. Это отказные native ветви; успешный Device-TLB + WAIT и фактическая выдача receipt в них не происходят.
- QEMU/CPL3 happy-path, аппаратные ITE/IQE/timeout в новом финализаторе и полная K8-регрессия остаются открыты. Этап 864 и DEV-04 не закрыты.
- Отчёт: UPDATE-16 (материал в рабочем архиве). Предэтапный snapshot остаётся `0a24203b11781a5fbd1dedbade7401a4633ae484`.

## Progress update — Device-TLB WAIT после requester quiesce (UPDATE-17)

- Устранено несовпадение: финализатор требовал `status 6`, но вложенные построители разрешали только активный домен либо quarantine. Остановленный requester теперь может сформировать свой Device-TLB descriptor и пару Device-TLB + WAIT.
- Публикация ограничена статусами `2` (active) и `6` (quiesced). Quarantine `3` может получить descriptor для teardown, но не QI-пару; teardown-pending `5` отклоняется без изменения кольца.
- `test_dma_domain_lifecycle` — PASS 1/1 за 19.550 с; `test_common_objects_and_devices` — PASS 1/1 за 19.402 с. Проверены SID/IOVA/token/completion и отказ status 5 без мутации QI-ring.
- В этой итерации QEMU не запускался; новый финализатор ещё не прошёл успешный аппаратный WAIT → receipt → per-handle unpin. CPL3 DMA ABI, полный lifecycle и K8 открыты; этап 864 и DEV-04 не закрыты.
- Отчёт: UPDATE-17 (материал в рабочем архиве). Предэтапный snapshot остаётся `0a24203b11781a5fbd1dedbade7401a4633ae484`.

## Progress update — гостевой DMA pin finalizer (UPDATE-18)

- Исправлен runtime gate: финализатор требует активный QI runtime `qi_готов == 4` (QIES enabled), а не `1` (буферы подготовлены). Это устранило безопасный отказ перед реальным QI.
- В QEMU guest mode 52 прошёл целевой путь: PCIe requester `01:00.0` quiesce с Bus Master off и Transactions Pending clear → точный unmap → Device-TLB invalidation + WAIT → per-handle unpin → production `p_end → p_reap`; UART содержит итоговый `DMA PIN FINALIZER COMPLETE`.
- `test_dma_domain_lifecycle` и `test_common_objects_and_devices` — PASS, по 1/1. EFI build успешен; EFI SHA-256 `c0fad8aa65337287f271d0955a16063bd7aaca19a5c20eb7ef02b7da1085daeb`; disk image SHA-256 `b5a5cc24b43c47312a30169805a20fc6c7fdd95b5dea324b49269b90c0f359a1`.
- Полная `qemu_acceptance.py` — FAIL после целевого пути: существующие UI-09 checks вывели `UI-09-746FAIL` и `UI-09-747FAIL`. Этот результат требует отдельного расследования.
- Pin-ledger создаётся kernel acceptance fixture; публичный CPL3 DMA ABI, production CPL3 lifecycle, аппаратные отказные ветви QI и K8-регрессия остаются открытыми. Этап 864 и DEV-04 не закрыты.
- Подробности: UPDATE-18 (материал в рабочем архиве). Предэтапный snapshot остаётся `0a24203b11781a5fbd1dedbade7401a4633ae484`.

## Progress update — полная гостевая приёмка DMA finalizer и UI-09 (UPDATE-19)

- `pci_uefi_first_mmio_page` раньше применял лимит ниже 4 ГиБ к каждому memory BAR из snapshot. Валидный 64-битный BAR4 второго NIC выше 4 ГиБ обнулял выбор BAR0 и оставлял syscall 91 без supervisor mapping. Теперь ограничения identity mapping применяются только к выбранному BAR0; остальные BAR валидируются общим PCI/UEFI registry validator.
- e1000 оставлен в контрактном BDF `02:00.0` (512); ATS VirtIO DMA requester отдельно остаётся на `01:00.0`.
- Полный `qemu_acceptance.py` — PASS, exit 0. UART подтвердил `DMA PIN FINALIZER COMPLETE`, UI-09-746 PASS и UI-09-747 PASS; `platform-report.json` подтверждает e1000 STATUS read, отказ границ/foreign owner, CPL3 syscall 91 и revoke.
- EFI build success: SHA-256 `737060f12e246fdba4983c6c787203ce7cca21b16119c37359c6625ded3c3cdf`; disk SHA-256 `44b3e31997b68f9a074a95616a88032022e2c9ce80f649894007b538685c30fa`.
- `test_dma_domain_lifecycle` — PASS 1/1 за 19.599 с; `test_common_objects_and_devices` — PASS 1/1 за 19.410 с.
- Границы: QEMU acceptance fixture всё ещё создаёт pin-ledger внутри kernel; публичный CPL3 allocate/map/unmap ABI, application-created DMA lifecycle, аппаратные QI refusal/timeout ветви, физический NIC и K8 открыты. Этап 864 и DEV-04 не закрыты.
- Подробности: UPDATE-19 (материал в рабочем архиве). Предэтапный snapshot остаётся `0a24203b11781a5fbd1dedbade7401a4633ae484`; новый этап не начинался.

## Progress update — фиксация active после подтверждения VT-d TE (UPDATE-39)

- В acceptance-пути сначала сохраняется фактическая квитанция global QI WAIT, затем включается VT-d Translation Enable с выключенным PCI Bus Master. Только после успешного GSTS readback домен переводится в software status `active` и увеличивается active accounting.
- Свежая сборка: `python tools/host/build.py --out TEMP/stage864-update39-dma-active-order-intel --platform-case network-pci-lease --iommu-test vtd-dma-edu-owner-pin-finalize` — SUCCESS; EFI SHA-256 `9db77735da3f20ef7934bc80f30313bdc278b8dc96db601cf4d17b9a0b5905b6`, image SHA-256 `7603a3c01342ed79c09a5d8364e2be7480f7198a2c48eedfa614d5b0f6d5f824`.
- `python tools/host/qemu_acceptance.py --build TEMP/stage864-update39-dma-active-order-intel --iommu-profile intel --timeout 120` — PASS. Гостевой журнал подтвердил порядок QI WAIT → TE enabled while requester quiesced → active commit → requester stop → exact unmap → Device-TLB WAIT → unpin → production reaper; faults=0, `KERNEL: halt`.
- Проверен acceptance lifecycle, не production syscall активации и не передача сетевого пакета. PCI Bus Master в этом owner-domain сценарии не включался. Физическая NIC/IOMMU, аппаратные QI refusal/timeout ветви и K8 остаются открытыми; этап 864/DEV-04 не закрыт.
- Отчёт UPDATE-39 (материал в рабочем архиве). Предэтапный snapshot этапа 864: `0a24203b11781a5fbd1dedbade7401a4633ae484`.
