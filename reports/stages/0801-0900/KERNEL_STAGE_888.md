# Этап 888 — DEV-04: контрольная K8-регрессия после E1000 TX

**Дата:** 30 ноября 2026 года  
**Результат:** PASS для host compiler/kernel/integration наборов и трёх стандартных Intel q35/TCG загрузок. Родительская карточка DEV-04 остаётся в работе.

## Предэтапный backup

Перед работой создан Office Git snapshot `5426d6472ed4c3b784b75ba2caa74dfe1ef74d26` (`888-k8-after-e1000-tx-ring`). Он включает предшествующий этап 887 и предшествует исправлению тестового assertion этого этапа.

## Исправление проверки

Первый полный запуск kernel suite выявил один сбой из 166 в `test_arp_resolution_failures_do_not_leave_pending_cache_entries`. Проверка читала ARP pending counter по абсолютному смещению в backing buffer, хотя `network_runtime()` размещает runtime с выравниванием на 4096 байт. При ненулевом выравнивании assertion попадал в посторонний байт буфера. Исправлена только адресация теста: смещение runtime вычисляется от фактического адреса и добавляется к offset счётчика. Изолированный тест проходил и до исправления; после исправления полный kernel suite пройден целиком.

## Результаты K8

| Набор | Результат |
|---|---:|
| Compiler: `python -m unittest discover -s tests/compiler -p "test_*.py" -v` | PASS, 40/40 |
| Kernel: `python -m unittest discover -s tests/kernel -p "test_*.py" -v` | PASS, 166/166, 554.071 с |
| Integration: `python -m unittest discover -s tests/integration -p "test_*.py" -v` | PASS, 26/26 |

Kernel suite дополнительно завершил встроенные SAFE-05 differential fuzz проверки пользовательских диапазонов, boot manifest и syscall buffer контрактов.

## Стандартная гостевая регрессия

Свежий стандартный профиль рабочего стола собран в `TEMP/stage888-k8-e1000-regression/desktop-build`. Один и тот же диск прошёл три последовательных запуска `qemu_acceptance.py` с Intel IOMMU профилем:

- QEMU 11.1.0, q35, TCG, 128 MiB, один CPU;
- результат каждого запуска: `PASS`;
- SHA-256 образа во всех отчётах: `4e1d184a701b2d737b3566285386f8eab2f828c45d1d0b0389a996f30fdd1e17`;
- во всех трёх отчётах подтверждены гостевой READY, проверка и исполнение тестового пакета, живые supervisor/candidate маршруты, готовность мыши и доставка mouse event;
- первый кадр рабочего стола виден, размер гостевого экрана 1280×800.

## Границы результата

Этап подтверждает общую программную регрессию и загрузку стандартного образа в QEMU. Это не повторная проверка двух E1000 TX дескрипторов из этапа 887, не проверка физического NIC или физического VT-d/IOMMU, не SMP и не полный критерий DEV-04. Поэтому карточка DEV-04 остаётся открытой.

## Артефакты

- Сборка и результаты: `TEMP/stage888-k8-e1000-regression/`.
- Итоги наборов: `compiler-tests.log`, `kernel-tests-rerun.log`, `integration-tests.log`.
- QEMU попытки и раздельные журналы/структурированные отчёты: `qemu-01/`, `qemu-02/`, `qemu-03/`.
- Стандартная сборка: `desktop-build/`; её `guseva-p0.img` соответствует хэшу, указанному выше.
- Предэтапный backup: `5426d6472ed4c3b784b75ba2caa74dfe1ef74d26`.
