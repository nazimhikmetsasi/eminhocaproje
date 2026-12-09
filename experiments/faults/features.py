"""Add radon metrics and AS1 construct counts to each mined function."""

import argparse
import ast
import sys
import textwrap
import tokenize
from pathlib import Path

from radon.complexity import cc_visit
from radon.metrics import h_visit, mi_visit
from radon.raw import analyze

from experiments.faults.mine import DESTINATION, FIELDS, SNAPSHOTS, read_csv, write_csv

RAW = ("loc", "lloc", "sloc", "comments", "multi", "blank")
HALSTEAD = ("h1", "h2", "N1", "N2", "vocabulary", "length", "volume",
            "difficulty", "effort", "time", "bugs")
FEATURES = ("branch_score", "line_span", "radon_cc", *RAW, *HALSTEAD, "mi")
CONSTRUCTS = ("with", "assert", "loop_else", "try_else")
NESTED = (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef, ast.Lambda)
OUTPUT_FIELDS = (*FIELDS, *FEATURES[2:], *CONSTRUCTS, "feature_error")


def segment(source: str, start: int, end: int) -> str:
    return textwrap.dedent("\n".join(source.split("\n")[start - 1 : end])) + "\n"


def radon_cc_by_line(source: str) -> dict[int, int]:
    result: dict[int, int] = {}

    def walk(blocks) -> None:
        for block in blocks:
            if hasattr(block, "methods"):
                walk(block.methods)
                walk(getattr(block, "inner_classes", []))
            else:
                result[block.lineno] = block.complexity
                walk(getattr(block, "closures", []))

    walk(cc_visit(source))
    return result


def function_features(source: str, start: int, end: int, cc_by_line: dict[int, int]) -> dict:
    code = segment(source, start, end)
    raw = analyze(code)
    halstead = h_visit(code).total
    values = {"radon_cc": cc_by_line.get(start)}
    values.update({name: getattr(raw, name) for name in RAW})
    values.update({name: getattr(halstead, name) for name in HALSTEAD})
    values["mi"] = mi_visit(code, True)
    return values


def construct_counts(code: str) -> dict[str, int]:
    """Constructs radon counts but this tool's branch score does not."""
    counts = dict.fromkeys(CONSTRUCTS, 0)
    stack = list(ast.parse(code).body[0].body)
    while stack:
        node = stack.pop()
        if isinstance(node, NESTED):
            continue
        if isinstance(node, (ast.With, ast.AsyncWith)):
            counts["with"] += 1
        elif isinstance(node, ast.Assert):
            counts["assert"] += 1
        elif isinstance(node, (ast.For, ast.AsyncFor, ast.While)) and node.orelse:
            counts["loop_else"] += 1
        elif isinstance(node, (ast.Try, ast.TryStar)) and node.orelse:
            counts["try_else"] += 1
        stack.extend(ast.iter_child_nodes(node))
    return counts


def main(argv: list[str] | None = None) -> None:
    sys.stdout.reconfigure(errors="backslashreplace")
    sys.stderr.reconfigure(errors="backslashreplace")
    parser = argparse.ArgumentParser(description="Fonksiyonlara radon metriklerini ekle.")
    parser.add_argument("--functions", type=Path, default=DESTINATION / "functions.csv")
    parser.add_argument("--snapshots", type=Path, default=SNAPSHOTS)
    parser.add_argument("--out", type=Path, default=DESTINATION / "features.csv")
    args = parser.parse_args(argv)
    groups: dict[tuple[str, str, str], list[dict]] = {}
    for row in read_csv(args.functions):
        groups.setdefault((row["project"], row["bug_id"], row["path"]), []).append(row)
    output, failed, cc_failed = [], 0, 0
    for (project, bug_id, path), rows in groups.items():
        try:
            with tokenize.open(args.snapshots / project / bug_id / path) as handle:
                source = handle.read()
        except (OSError, SyntaxError, UnicodeDecodeError) as error:
            output.extend({**row, "feature_error": type(error).__name__} for row in rows)
            failed += len(rows)
            continue
        try:
            cc = radon_cc_by_line(source)
        except Exception:  # ponytail: radon kendi ayrıştırıcısında düşerse CC boş kalır
            cc = {}
            cc_failed += 1
        for row in rows:
            start, end = int(row["start_line"]), int(row["end_line"])
            try:
                values = function_features(source, start, end, cc)
                values.update(construct_counts(segment(source, start, end)))
                values["feature_error"] = ""
            except Exception as error:  # third-party analysis boundary; reason is recorded
                values = {"feature_error": type(error).__name__}
                failed += 1
            output.append({**row, **values})
    write_csv(args.out, OUTPUT_FIELDS, output)
    print(f"{len(output)} fonksiyon, {failed} öznitelik hatası, {cc_failed} dosyada radon CC hatası", flush=True)


if __name__ == "__main__":
    main()
