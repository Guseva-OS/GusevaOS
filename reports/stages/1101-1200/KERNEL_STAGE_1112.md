# Этап1112 — удержание ресурсов BLK helper

Статус: код собран, без исполнения и PASS.

1112 — общий гостевой BLK helper получил удерживаемый учёт своих ресурсов вместо потери локальных ссылок при отказе cleanup. Data1968 хранит metadata reserve и mapped bit0; сама metadata page приватна, никогда не передаётся grant. Сразу после получения сохраняются точные reserve/page/grant/request reserve/request page, затем каждый слот очищается только после подтверждённого освобождения. Порядок: request unmap→request reserve release→data grant revoke→data unmap→data reserve release→metadata unmap/release. Отказ на шаге прекращает дальнейшую очистку и сохраняет остаток для следующей попытки. Map-failure metadata оставляет её reserve доступным для release; дополнительной кучи или новых syscall нет.

После успешной отправки записываются pending, полный peer ID, фактический монотонный request ID, RECEIVE и message buffer. Отсутствие ответа не считается завершением: grant и обе страницы не освобождаются, новое I/O блокируется. Cleanup делает до8 неблокирующих receive-проверок позднего ответа по точным peer/request ID и нулевому request ticket; посторонние запросы получают IPC_FULL. Только после подтверждения ответа разрешена очистка. Это подтверждение окончания обработки peer, не доказательство физического прекращения устройства или отката записи; прежний BLK disposition/unknown контракт сохраняется. Если подтверждение не пришло, ограниченный набор остаётся удержанным до разрешения состояния или завершения компонента; не создаются новые операции/страницы поверх него.

USER и SYSTEM вызывают cleanup в основном цикле, без нового клиентского I/O. Неуспех закрывает доступность тома/каталога; SYSTEM сбрасывает upload/export, не объявляя unknown откатом. Успешная поздняя очистка сама не открывает том: нужен прежний явный mount/recovery. На штатном пути освобождается и metadata page, data1968 возвращается0. Пиковое число принадлежащих helper отображённых страниц —3 вместо2; metadata ограничена одной страницей на текущий сериализованный transfer. При выходе компонента оставшиеся kernel-owned reservations/pages/grants входят в обычный lifecycle cleanup.

TEMP/safe09-kernel-1112 собран; build_state.validate сверил source fingerprint и образы без исполнения. EFI3026944 Б, SHA-256 c2db73be1ea8e9d38ed8f0b079900b3e41676df76798a3b341e4c48b9d36bc1f; image SHA-256 dffcd159433e7d7022af112598221316de8383e90d504458dc98ca3f60fa1a5a. GSL/C/Clang и staged diff завершены; статически сверены область1968, snapshot-private metadata, запись ссылок до следующего syscall, partial cleanup, full-ID late reply и запрет нового I/O при pending. QEMU/K8/нативные runtime/физические испытания не запускались. Исполнение отказов, фактический возврат квот и quiescence ещё не подтверждены. SAFE-09/KERNEL1.0 и PASS-статусы не менялись.

Новых исходников нет. Изменения относительно предыдущего feature-коммита:

```
10	0	CHANGELOG.md
10	0	docs/architecture/FILE_SERVICE_CONTRACT.md
15	7	docs/architecture/safe09-passports/IMPLEMENTATION_MATRIX.md
93	7	src/services/блоки_и_журнал.gsl
2	0	src/services/служба_пользовательских_файлов.gsl
2	0	src/services/служба_системных_пакетов.gsl
```
