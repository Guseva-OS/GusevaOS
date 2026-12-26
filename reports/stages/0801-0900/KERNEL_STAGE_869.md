# Этап 869 — диагностика IQE и фиксация отказа QI

**Дата:** 30 ноября 2026 года  
**Результат:** PASS для целевого Intel q35/TCG QEMU IQE fail-closed acceptance.  
**Родительский этап 864 / активная карточка DEV-04-660:** остаются в работе.

## Что исправлено

- После ошибки VT-d ядро читает `IQERCD` (MMIO offset `0xB0`) и выводит raw value и cause code, пока `FSTS.IQE` ещё установлен и до любого возможного W1C/восстановления.
- Латч runtime state `5` перенесён на CPL3 teardown caller, где доступно настоящее kernel state. DMA helper получает адрес DMA registry; запись статуса runtime в эту область была ошибкой.
- При аппаратном `FSTS.IQE/ICE/ITE` shared QI runtime немедленно переводится в отказное состояние. QI buffers, owner и pinned page остаются удержанными; повторные операции не считают runtime здоровым.
- Уточнена QEMU приемка после изменения Stage 868: DMA-домен со status `6` — это проверенный `requester-stop`, а не quarantine status `3`. При IQE он остаётся в `verified-stop (6)`; владелец находится в draining, pin state `16`, runtime status `5`. Host report больше не называет этот домен quarantined.

## Подтверждение

Свежая сборка профиля `vtd-dma-edu-owner-pin-finalize-qi-iqe` и Intel q35/TCG QEMU acceptance завершились PASS. Гость подтвердил:

- `FSTS=16` (IQE), `IQH=48`, `IQT=80`, WAIT completion `0`;
- syscall 95 вернул `IPC_DENIED` после requester quiesce;
- owner component state `3` (draining), одна pin-запись удержана в state `16`, DMA-domain status `6` сохранён;
- QI runtime status `5` зафиксировал отказ; release не выполнен;
- QEMU сообщил `IQERCD raw=0`, cause code `0` («info unavailable» для совместимого с этой редакцией VT-d); причина в этом запуске машинно не расшифрована.

Команда:

```powershell
python -X utf8 tools/host/build.py --out TEMP/stage869-qi-iqe-record --platform-case network-pci-lease --iommu-test vtd-dma-edu-owner-pin-finalize-qi-iqe
python -X utf8 tools/host/qemu_acceptance.py --build TEMP/stage869-qi-iqe-record --iommu-profile intel --timeout 90
```

Отчёт QEMU: `TEMP/stage869-qi-iqe-record/platform-report.json`; гостевой журнал: `TEMP/stage869-qi-iqe-record/boot.log`; полный список сборки и трасс: `TEMP/stage869-qi-iqe-record/artifact-inventory.md`. Сверенные hashes из фактических `build-report.json` и файлов результата: EFI SHA-256 `2ef91d2a24c26d5bd281a6df9207799693e16bbb49197321a1ec02b3bf072092`, образ SHA-256 `f2be47d24905a27dc55241f1acae60a992e2d058592ea035dda39b9fd7d9ce8e`.

Предэтапный backup: commit `8d94f2ddfaea9d3d577661bb683be8c68ed19dbe`, ветка `office/backup/stage-snapshots`.

## Ограничения и следующий критерий

Это один отказной QEMU-сценарий на одном CPU. Нативный QI recovery и аппаратная NIC/IOMMU не проверялись; полная K8-регрессия после Stage 869 не запускалась (контрольная K8 точка Stage 868 прошла до этого локального изменения). Автоматическое снятие latch или освобождение pin не добавлялись. Согласно Intel VT-d Architecture Specification Rev. 5.0, при IQE очередь прекращает выбирать новые descriptors до очистки IQE; software должен исправить причину ошибки прежде чем очистить IQE, а IQH указывает descriptor, вызвавший ошибку. Поэтому следующий этап должен проверить восстановление только после определения причины и исправления именно заблокированного descriptor; иначе ресурсы остаются удержанными.

Stage 869 не закрывает Stage 864 или DEV-04.
