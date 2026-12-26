"""Build the public numeric summaries and indexes from the stage archive."""

import argparse
import json
import re
from collections import defaultdict
from pathlib import Path
from posixpath import relpath


ROOT = Path(__file__).resolve().parents[1]
ARCHIVE = Path("reports/stages")
REPORT = re.compile(r"KERNEL_STAGE_(\d+)\.md")
K8_GROUPS = ("compiler", "kernel", "integration")


def range_name(number):
    first = (number - 1) // 100 * 100 + 1
    return f"{first:04d}-{first + 99:04d}"


def read_archive():
    groups = defaultdict(list)
    reports = {}
    for path in sorted((ROOT / ARCHIVE).glob("*/KERNEL_STAGE_*.md")):
        match = REPORT.fullmatch(path.name)
        if not match:
            raise ValueError(f"Недопустимое имя отчёта {path}")
        number = int(match[1])
        if number in reports or path.parent.name != range_name(number):
            raise ValueError(f"Неверный диапазон или дублирующийся этап {path}")
        title = next(
            (line[2:].strip() for line in path.read_text(encoding="utf-8-sig").splitlines()
             if line.startswith("# ")),
            f"Этап {number}",
        )
        title = re.sub(r"([|\[\]])", r"\\\1", title)
        reports[number] = path.relative_to(ROOT)
        groups[path.parent.name].append((number, path.name, title))
    if not reports:
        raise ValueError("Архив не содержит номерных отчётов.")
    return reports, groups


def latest_k8(reports):
    results = []
    for path in sorted((ROOT / ARCHIVE).glob("*/KERNEL_STAGE_*.k8.json")):
        data = json.loads(path.read_text(encoding="utf-8"))
        stage = data["stage"]
        build = data["build"]
        groups = data["groups"]
        if (
            type(stage) is not int or stage not in reports
            or path.relative_to(ROOT) != reports[stage].with_suffix(".k8.json")
            or type(build) is not int or not 1 <= build <= stage
            or data["schema_version"] != 1
            or data["result"] != "PASS"
            or set(groups) != set(K8_GROUPS)
            or not re.fullmatch(r"[a-f0-9]{64}", data["image_sha256"])
        ):
            raise ValueError(f"Неверные сведения о полной K8: {path}")
        for group in groups.values():
            tested, passed, skipped = (group[key] for key in ("tests", "passed", "skipped"))
            if (
                any(type(value) is not int or value < 0 for value in (tested, passed, skipped))
                or tested == 0 or passed + skipped != tested
            ):
                raise ValueError(f"Несогласованные счётчики K8: {path}")
        results.append(data)
    if not results:
        raise ValueError("В архиве отсутствуют структурированные результаты K8.")
    return max(results, key=lambda data: data["stage"])


def replace_block(path, body):
    source = (ROOT / path).read_text(encoding="utf-8")
    pattern = r"(?m)^(<!-- project-status:start -->)\n[\s\S]*?^(<!-- project-status:end -->)$"
    updated, count = re.subn(pattern, lambda m: f"{m[1]}\n\n{body}\n\n{m[2]}", source)
    if count != 1:
        raise ValueError(f"Ожидался один блок сводки в {path}")
    return updated


def markdown_link(label, from_path, to_path):
    return f"[{label}]({relpath(to_path.as_posix(), from_path.parent.as_posix())})"


def status_blocks(reports, result):
    latest = max(reports)
    stage, build, groups = (result[k] for k in ("stage", "build", "groups"))
    passed, total, skipped = (
        sum(group[key] for group in groups.values()) for key in ("passed", "tests", "skipped")
    )

    for filename in (
        "README.md", "README.en.md", "ROADMAP.md", "CHANGELOG.md", "reports/README.md",
        "gsl-examples/README.md", "architecture/README.md", "screenshots/README.md",
    ):
        path = Path(filename)
        if filename == "README.en.md":
            latest_link = markdown_link(f"Stage {latest}", path, reports[latest])
            evidence = markdown_link(f"K8 report for stage {stage}", path, reports[stage])
            yield path, (
                f"**Latest published report:** {latest_link} · {len(reports)} reports.\n\n"
                f"**Latest confirmed full K8:** {passed}/{total} passed, {skipped} skipped. "
                f"Build {build}. {evidence}.\n\n"
                f"Compiler: {groups['compiler']['tests']} · Kernel: {groups['kernel']['tests']} "
                f"· Integration: {groups['integration']['tests']}."
            )
            continue

        latest_link = markdown_link(f"этап {latest}", path, reports[latest])
        evidence = markdown_link(f"отчёт этапа {stage}", path, reports[stage])
        lines = [f"**Последний опубликованный отчёт** — {latest_link}. В архиве {len(reports)} отчётов."]
        if filename == "gsl-examples/README.md":
            compiler = groups["compiler"]
            lines.append(
                f"**Компилятор в последней полной K8** — {compiler['passed']}/{compiler['tests']}, "
                f"пропусков {compiler['skipped']}. Сборка {build}, {evidence}."
            )
        elif filename in ("README.md", "ROADMAP.md", "reports/README.md", "CHANGELOG.md"):
            lines.append(
                f"**Последняя подтверждённая полная K8** — {passed}/{total}, "
                f"пропусков {skipped}. Сборка {build}, {evidence}."
            )
            if filename in ("README.md", "reports/README.md"):
                lines.append(
                    f"Компилятор — {groups['compiler']['tests']} · Ядро — {groups['kernel']['tests']} "
                    f"· Интеграция — {groups['integration']['tests']}."
                )
        yield path, "\n\n".join(lines)


def archive_indexes(groups, count):
    index = [
        "# Этапы разработки Guseva OS", "",
        f"В архиве {count} номерных отчётов. В них описаны изменения, результаты проверок "
        "и ограничения соответствующей сборки.", "",
        "История включает ранние [записи дневника](https://osguseva.ru/diary.html) "
        "и [обзор ключевых результатов](../../CHANGELOG.md). Пропуски в нумерации означают, "
        "что в этом архиве нет отдельного отчёта с таким номером. Первые пять рубежей "
        "отмечены под историческими названиями в отчётах 008–012.", "",
        "Ссылки на локальные журналы, образы и артефакты обозначены как материалы рабочего архива.",
        "", "| Диапазон | Отчётов |", "| --- | ---: |",
    ]
    for name in sorted(groups, reverse=True):
        entries = sorted(groups[name], reverse=True)
        span = f"{entries[-1][0]}–{entries[0][0]}"
        index.append(f"| [{span}]({name}/README.md) | {len(entries)} |")
        rows = ["[Все этапы](../README.md)", "", f"# Этапы {span}", "", "| Номер | Отчёт |", "| ---: | --- |"]
        rows.extend(f"| {number} | [{title}]({filename}) |" for number, filename, title in entries)
        yield ARCHIVE / name / "README.md", "\n".join(rows) + "\n"
    yield ARCHIVE / "README.md", "\n".join(index) + "\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Проверить актуальность без записи.")
    args = parser.parse_args()
    reports, groups = read_archive()
    result = latest_k8(reports)
    outputs = dict(archive_indexes(groups, len(reports)))
    outputs.update((path, replace_block(path, body)) for path, body in status_blocks(reports, result))
    stale = []
    for path, content in outputs.items():
        target = ROOT / path
        if not target.is_file() or target.read_text(encoding="utf-8") != content:
            stale.append(path.as_posix())
            if not args.check:
                target.write_text(content, encoding="utf-8")
    if stale:
        print("\n".join(stale))
    return int(args.check and bool(stale))


if __name__ == "__main__":
    raise SystemExit(main())
