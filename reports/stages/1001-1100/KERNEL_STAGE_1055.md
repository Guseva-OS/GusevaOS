# Этап 1055 — SAFE-09: привязка дочернего права к родителю

# SAFE-09 / FS-01 — этап 1055

PASS ограниченного UP/QEMU профиля: каталог выдан клиенту, дочерний READ разрешён, после закрытия родителя возвращён IPC_STALE. 4 CPL3-компонента, faults=0, возвращено 174 страницы, записей нет. SHA-256 образа b2e082c0462a98f3088c6017106def9951446074f1776f3094b020723b0ec650.

Дочерний объект в этом профиле выбирает доверенная FS из ранее разрешённого пути. Полного поиска имени внутри переданного parent, проверки чужого parent и всех вариантов OPEN_CHILD пока нет. Критерии 2 и 3 остаются открытыми.

QEMU (материал в рабочем архиве)

| Файл | Строк |
|---|---:|
| `src/kernel/core/platform_core.gsl` | 1490 |
| `src/kernel/core/platform_runtime.gsl` | 6619 |
| `src/kernel/core/platform_acceptance.gsl` | 3127 |
| `src/services/fs01_файловая_служба.gsl` | 1293 |
| `src/apps/fs01_клиент_запроса.gsl` | 458 |
| `tools/host/build_impl.py` | 1308 |
| `tools/host/platform_check.py` | 6262 |
| `tools/host/qemu_acceptance.py` | 8400 |

Предэтапный Office snapshot: a5849237410cdd2bcb8ab87555b8232ca78931b4.
