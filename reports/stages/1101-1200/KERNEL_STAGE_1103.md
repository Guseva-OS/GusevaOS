# Этап 1103 — verified SYSTEM snapshot export

Статус: код собран, без исполнения и PASS.

1103 — SYSTEM-служба получила путь выдачи заново проверенного приватного snapshot для доверенного runtime loader: EXPORT BEGIN10 читает текущую запись с носителя, повторяет parser/hash/signature/key/generation/dependency проверки и сохраняет именно допущенные байты. CHUNK11 передаёт manifest, подпись Ed25519 и GUP1 по порядку в owner-issued RW grant; kernel syscall78 проверяет соответствие владельца страницы отправителю активного ticket. CLOSE12, timeout, revoke namespace, STOP и потеря ACK завершают сессию. При ошибке detach адрес mapping сохраняется для повторной очистки, новые операции прекращаются. Экспорт и upload/mount/init сериализованы.

Bootstrap24 добавляет полный exporter ID к прежним capacity/namespace; bootstrap16 остаётся совместимым без отдельного exporter. Storage controller передаёт ID своего доверенного root-контроллера, создаёт через kernel40 SEND с этим holder и возвращает его по method5. Обычным CPL3 канал не выдаётся; экспортёр не получает upload/publish/stop полномочия. Export token объединяет UID namespace и счётчик, сессия дополнительно связана с полным sender ID. BEGIN extra сообщает точные размеры manifest/GUP, CHUNK — header session/offset/count/version и до4064 Б. Пустая boot key policy не заменяется ключом из запроса и закрывает допуск.

TEMP/safe09-kernel-1103 собран; build_state.validate сверил source fingerprint и образы без исполнения. EFI2940416 Б, SHA-256 d0ae7692c21d0b518afa42c70cd55be1cfcdbb5db3d8ef73fa464c18dbc5554f; image SHA-256 3148da67ed49c73c9c9d5e175d1ad67265a48c7fedac6443db4e3ffd916e7345. SYSTEM GUP66952 Б, код62792, entry58324, SHA-256 2825e2db6436b2db882f98ddca24563582fa8f2a0abdf3f042f0b6daf93a556e; controller GUP17352 Б, SHA-256 44b7a515510ce4ede76944239d98336087cb12aa5ec54da3c1b83ae422af5db6. Standalone SYSTEM GUP62856 Б, SHA-256 8a55c1bd72479ca29e7822dafcc4e727c8f344d4bf1c77ff2ec1c5fbee23c3f9. Статически сверены source diff, full-ID/bootstrap/channel binding, stream bounds, serialization, cursor/timeout/ACK и retained detach. QEMU/K8/нативные runtime/физические испытания не запускались.

Ограничения: загрузчик ещё не включает полученные байты в kernel runtime catalog и не запускает это поколение. Export не является активацией или доказательством работы UPDATE/rollback. Значение channel/token или успешная сборка не считаются доверенным запуском. Гостевой путь и ошибки освобождения ещё не подтверждены исполнением. Остальные программные пробелы, статус приёмки SAFE-09/KERNEL 1.0 и состав43 позиций сохраняются.

Новых исходников нет. SYSTEM-служба — 294 строки, storage controller — 245 строк.

Добавлено/удалено относительно предыдущего feature-коммита:

```
10	0	CHANGELOG.md
10	0	docs/architecture/FILE_SERVICE_CONTRACT.md
11	3	docs/architecture/safe09-passports/IMPLEMENTATION_MATRIX.md
12	3	src/services/диспетчер_системного_хранилища.gsl
114	16	src/services/служба_системных_пакетов.gsl
```
