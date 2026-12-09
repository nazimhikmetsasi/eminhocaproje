"""Read BugsInPy project and bug metadata."""

import re
from dataclasses import dataclass
from pathlib import Path

INFO_LINE = re.compile(r'^\s*([A-Za-z_]+)\s*=\s*"(.*)"\s*$')


@dataclass(frozen=True)
class Bug:
    project: str
    bug_id: int
    github_url: str
    buggy_commit: str
    fixed_commit: str


def read_info(text: str) -> dict[str, str]:
    values = {}
    for line in text.splitlines():
        match = INFO_LINE.match(line)
        if match:
            values[match[1]] = match[2]
    return values


def load_bugs(root: Path, projects: list[str] | None = None) -> list[Bug]:
    base = Path(root) / "projects"
    names = projects or sorted(p.name for p in base.iterdir() if p.is_dir())
    bugs = []
    for name in names:
        info = read_info((base / name / "project.info").read_text(encoding="utf-8"))
        url = info["github_url"].rstrip("/")
        bug_dirs = [p for p in (base / name / "bugs").iterdir() if p.name.isdigit()]
        for bug_dir in sorted(bug_dirs, key=lambda p: int(p.name)):
            bug = read_info((bug_dir / "bug.info").read_text(encoding="utf-8"))
            bugs.append(
                Bug(name, int(bug_dir.name), url, bug["buggy_commit_id"], bug["fixed_commit_id"])
            )
    return bugs
