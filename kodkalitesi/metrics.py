import ast
import warnings

from kodkalitesi.models import FunctionMetric

SCOPE_NODES = (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef, ast.Lambda)
DECISION_NODES = (
    ast.If,
    ast.IfExp,
    ast.For,
    ast.AsyncFor,
    ast.While,
    ast.ExceptHandler,
)


def decision_points(node: ast.AST) -> int:
    if isinstance(node, SCOPE_NODES):
        return 0

    points = 0
    if isinstance(node, DECISION_NODES):
        points = 1
    elif isinstance(node, ast.BoolOp):
        points = len(node.values) - 1
    elif isinstance(node, ast.comprehension):
        points = 1 + len(node.ifs)
    elif isinstance(node, ast.match_case):
        is_default = (
            isinstance(node.pattern, ast.MatchAs) and node.pattern.pattern is None
        )
        points = 2 if node.guard is not None else int(not is_default)

    return points + sum(decision_points(child) for child in ast.iter_child_nodes(node))


class FunctionCollector(ast.NodeVisitor):
    def __init__(self, path: str) -> None:
        self.path = path
        self.scope: list[tuple[str, bool]] = []
        self.functions: list[FunctionMetric] = []

    def visit_ClassDef(self, node: ast.ClassDef) -> None:
        self.scope.append((node.name, True))
        for statement in node.body:
            self.visit(statement)
        self.scope.pop()

    def visit_FunctionDef(self, node: ast.FunctionDef | ast.AsyncFunctionDef) -> None:
        is_method = bool(self.scope and self.scope[-1][1])
        prefix = "async_" if isinstance(node, ast.AsyncFunctionDef) else ""
        self.scope.append((node.name, False))
        end_line = node.end_lineno or node.lineno
        self.functions.append(
            FunctionMetric(
                path=self.path,
                qualified_name=".".join(name for name, _ in self.scope),
                kind=prefix + ("method" if is_method else "function"),
                start_line=node.lineno,
                end_line=end_line,
                line_span=end_line - node.lineno + 1,
                branch_score=1
                + sum(decision_points(statement) for statement in node.body),
            )
        )
        for statement in node.body:
            self.visit(statement)
        self.scope.pop()

    visit_AsyncFunctionDef = visit_FunctionDef


def analyze_source(source: str, relative_path: str) -> list[FunctionMetric]:
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", SyntaxWarning)
        tree = ast.parse(source, filename=relative_path)
        # Compilation catches context errors such as a break outside a loop.
        compile(tree, relative_path, "exec", dont_inherit=True)
    collector = FunctionCollector(relative_path)
    collector.visit(tree)
    return collector.functions
