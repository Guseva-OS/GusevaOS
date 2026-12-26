# Этап 151 — SAFE-04: PTE-проверка IPC payload

**Состояние:** адресный native-критерий переменного payload syscall 6 и чтения syscall 55 принят; SAFE-04 остаётся в работе.

## Результат

- Syscall 6 отправляет 131-байтовый payload со второй виртуальной страницы, отображённой Present/User/NX без Writable. Заголовок запроса остаётся на отдельной writable User/NX странице.
- При PTE payload без User syscall возвращает `IPC_BAD_POINTER`; запрос не появляется, учёт страниц/ссылок отправителя и получателя не меняется. Заголовок уже скопирован во внутреннюю scratch-область до проверки следующей страницы — её неизменность здесь не заявляется.
- При read-only User/NX payload запрос успешно создаётся. После перезаписи исходной страницы получатель получает исходные 131 байт через syscall 55; read-only output PTE отклоняется без изменения выходного буфера, writable PTE принимает payload и сохраняет 8 контрольных байт за его концом.
- После завершения компонентов возвращённый payload-кадр снова доступен PMM; capability, ссылки и учёт очищены.
- Целевая команда: `$env:GUSEVA_PLATFORM_TEST_COUNTS='1'; $env:GUSEVA_PLATFORM_TEST_SAFE04_IPC_ONLY='1'; python -m unittest tests.kernel.test_platform.PlatformTests.test_common_objects_and_devices -v` — 1 unittest PASS.

## Границы

Проверен один последовательный native IPC payload длиной 131 байт, пересекающий границу страниц; сценарий использует один CPU. Максимальный payload, конкурентное изменение PTE, SMP и отказные PTE в QEMU не проверялись. Полный SAFE-04 остаётся открытым.
