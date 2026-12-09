"""Select reproducible single-operator replacements without regenerating source."""

import ast
import hashlib
from collections import defaultdict
from dataclasses import dataclass

from kodkalitesi.models import FunctionMetric

REPLACEMENTS = {"<": "<=", "<=": "<", ">": ">=", ">=": ">", "==": "!=", "!=": "=="}


@dataclass(frozen=True)
class Site:
    path: str
    qualified_name: str
    line: int
    column: int  # zero-based UTF-8 byte offset
    old: str
    new: str

    def mutate(self, source: str) -> str:
        lines = source.splitlines(keepends=True)
        line = lines[self.line - 1].encode("utf-8")
        end = self.column + len(self.old)
        if line[self.column : end] != self.old.encode():
            raise ValueError("Deney kaynağı seçilen operatörle eşleşmedi.")
        lines[self.line - 1] = (
            line[: self.column] + self.new.encode() + line[end:]
        ).decode()
        return "".join(lines)

    def ordering(self) -> bytes:
        key = f"YZM4313-v1|{self.path}|{self.qualified_name}|{self.line}|{self.column}|{self.old}"
        return hashlib.sha256(key.encode()).digest()


def sites(source: str, path: str, functions: list[FunctionMetric]) -> list[Site]:
    lines = source.encode("utf-8").splitlines()
    groups = defaultdict(list)
    for node in ast.walk(ast.parse(source)):
        if (
            not isinstance(node, ast.Compare)
            or len(node.ops) != 1
            or node.lineno != node.end_lineno
        ):
            continue
        offset = node.left.end_col_offset
        gap = lines[node.lineno - 1][offset : node.comparators[0].col_offset]
        token = gap.strip().decode("utf-8")
        if token not in REPLACEMENTS:
            continue
        owners = [
            f
            for f in functions
            if f.path == path and f.start_line <= node.lineno <= f.end_line
        ]
        if owners:
            owner = min(owners, key=lambda f: f.line_span)
            site = Site(
                path,
                owner.qualified_name,
                node.lineno,
                offset + len(gap) - len(gap.lstrip()),
                token,
                REPLACEMENTS[token],
            )
            groups[owner.qualified_name].append(site)
    return [
        item
        for name in sorted(groups)
        for item in sorted(groups[name], key=Site.ordering)[:3]
    ]
