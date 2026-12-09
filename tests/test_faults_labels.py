from experiments.faults.labels import changed_old_lines, faulty_functions, is_source_path
from kodkalitesi.metrics import analyze_source

DIFF = """diff --git a/pkg/a.py b/pkg/a.py
index 1..2 100644
--- a/pkg/a.py
+++ b/pkg/a.py
@@ -3,2 +3,2 @@ def f():
-    x = 1
-    y = 2
+    x = 3
+    y = 4
@@ -10,0 +11,1 @@ def g():
+    return 0
@@ -20 +21 @@
--- removed line that looks like a header
+++ added line
diff --git a/tests/test_a.py b/tests/test_a.py
--- a/tests/test_a.py
+++ b/tests/test_a.py
@@ -1 +1 @@
-x
+y
diff --git a/README.md b/README.md
--- a/README.md
+++ b/README.md
@@ -1 +1 @@
-a
+b
"""


def test_changed_old_lines_keeps_source_files_only():
    assert changed_old_lines(DIFF) == {"pkg/a.py": {3, 4, 10, 20}}


def test_insertion_at_file_start_maps_to_first_line():
    diff = "diff --git a/m.py b/m.py\n--- a/m.py\n+++ b/m.py\n@@ -0,0 +1 @@\n+import os\n"
    assert changed_old_lines(diff) == {"m.py": {1}}


def test_is_source_path():
    assert is_source_path("pkg/core.py")
    for path in ("tests/x.py", "pkg/test_x.py", "pkg/x_test.py", "conftest.py", "a.txt"):
        assert not is_source_path(path)


SOURCE = """def dis(x):
    def ic(y):
        return y + 1
    return ic(x)


def yalniz():
    return 2
"""


def test_innermost_function_gets_the_label():
    functions = analyze_source(SOURCE, "m.py")
    assert faulty_functions(functions, {3}) == {("dis.ic", 2)}
    assert faulty_functions(functions, {4, 8}) == {("dis", 1), ("yalniz", 7)}
    assert faulty_functions(functions, {6}) == set()
