"""Map a bug-fix diff onto the functions of the buggy version."""

import re
from pathlib import PurePosixPath

from kodkalitesi.models import FunctionMetric

HUNK = re.compile(r"^@@ -(\d+)(?:,(\d+))? \+\d+(?:,\d+)? @@")
TEST_DIRS = frozenset({"test", "tests", "testing"})


def is_source_path(path: str) -> bool:
    pure = PurePosixPath(path)
    name = pure.name.lower()
    if pure.suffix != ".py" or name == "conftest.py":
        return False
    if name.startswith("test_") or name.endswith("_test.py"):
        return False
    return not TEST_DIRS & {part.lower() for part in pure.parts[:-1]}


def changed_old_lines(diff: str) -> dict[str, set[int]]:
    """Old-side line numbers touched by a `git diff -U0` patch, per source file."""
    # ponytail: git quotes paths with unusual characters; such files are skipped.
    changed: dict[str, set[int]] = {}
    current = None
    in_header = False
    for line in diff.splitlines():
        if line.startswith("diff --git "):
            in_header, current = True, None
        elif in_header and line.startswith("--- "):
            target = line[4:]
            path = target[2:] if target.startswith("a/") else None
            current = path if path and is_source_path(path) else None
        elif line.startswith("@@"):
            in_header = False
            match = HUNK.match(line)
            if current and match:
                start = int(match[1])
                count = 1 if match[2] is None else int(match[2])
                lines = changed.setdefault(current, set())
                if count == 0:
                    lines.add(max(start, 1))  # insertion after old line `start`
                else:
                    lines.update(range(start, start + count))
    return changed


def faulty_functions(
    functions: list[FunctionMetric], lines: set[int]
) -> set[tuple[str, int]]:
    """A changed line belongs to the innermost function whose range contains it."""
    faulty = set()
    for line in lines:
        containing = [f for f in functions if f.start_line <= line <= f.end_line]
        if containing:
            inner = max(containing, key=lambda f: f.start_line)
            faulty.add((inner.qualified_name, inner.start_line))
    return faulty
