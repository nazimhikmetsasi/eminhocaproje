from dataclasses import dataclass, field
from platform import python_version

SCHEMA_VERSION = 1
METRIC_RULES_VERSION = 1
BRANCH_THRESHOLD = 10
LINE_THRESHOLD = 50


@dataclass(frozen=True)
class FunctionMetric:
    path: str
    qualified_name: str
    kind: str
    start_line: int
    end_line: int
    line_span: int
    branch_score: int


@dataclass(frozen=True)
class ScanIssue:
    path: str
    kind: str
    line: int | None = None
    is_directory: bool = False


@dataclass(frozen=True)
class ScanResult:
    functions: list[FunctionMetric]
    issues: list[ScanIssue]
    scanned_files: int
    failed_files: int
    excluded_files: int
    python_version: str = field(default_factory=python_version)


@dataclass(frozen=True)
class FunctionChange:
    path: str
    qualified_name: str
    status: str
    before: FunctionMetric | None = None
    after: FunctionMetric | None = None

    @property
    def branch_delta(self) -> int | None:
        if self.status == "matched" and self.before and self.after:
            return self.after.branch_score - self.before.branch_score
        return None

    @property
    def line_delta(self) -> int | None:
        if self.status == "matched" and self.before and self.after:
            return self.after.line_span - self.before.line_span
        return None


@dataclass(frozen=True)
class ComparisonResult:
    changes: list[FunctionChange]
    before: ScanResult
    after: ScanResult
