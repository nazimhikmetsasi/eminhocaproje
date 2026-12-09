from collections import defaultdict

from kodkalitesi.models import (
    ComparisonResult,
    FunctionChange,
    FunctionMetric,
    ScanResult,
)


def index_functions(scan: ScanResult) -> dict[tuple[str, str], list[FunctionMetric]]:
    indexed = defaultdict(list)
    for item in scan.functions:
        indexed[item.path, item.qualified_name].append(item)
    return indexed


def compare_scans(before: ScanResult, after: ScanResult) -> ComparisonResult:
    old = index_functions(before)
    new = index_functions(after)
    issues = before.issues + after.issues
    bad_files = {issue.path for issue in issues if not issue.is_directory}
    bad_dirs = {issue.path for issue in issues if issue.is_directory}
    changes = []

    for path, name in sorted(old.keys() | new.keys()):
        previous = old.get((path, name), [])
        current = new.get((path, name), [])
        if path in bad_files or any(
            directory == "." or path == directory or path.startswith(directory + "/")
            for directory in bad_dirs
        ):
            status = "unmeasured"
        elif len(previous) > 1 or len(current) > 1:
            status = "ambiguous"
        elif not previous:
            status = "added"
        elif not current:
            status = "removed"
        else:
            status = "matched"
        changes.append(
            FunctionChange(
                path,
                name,
                status,
                before=previous[0] if len(previous) == 1 else None,
                after=current[0] if len(current) == 1 else None,
            )
        )

    return ComparisonResult(changes, before, after)
