import pytest


@pytest.mark.parametrize(
    ("body", "score"),
    [
        ("return 0", 1),
        ("if a and b:\n    return 1", 3),
        ("if a:\n    pass\nelif b:\n    pass\nelse:\n    pass", 3),
        ("async for item in items:\n    pass", 2),
        ("try:\n    work()\nexcept ValueError:\n    pass", 2),
        ("return [x for x in items if x]", 3),
        ("match x:\n    case 1 if y:\n        pass\n    case _:\n        pass", 3),
    ],
)
def test_dallanma_puani(body, score):
    from kodkalitesi.metrics import analyze_source

    prefix = "async " if body.startswith("async ") else ""
    source = f"{prefix}def f():\n    " + body.replace("\n", "\n    ")
    assert analyze_source(source, "ornek.py")[0].branch_score == score


def test_ic_kapsam_dekorator_ve_satir_araligi():
    from kodkalitesi.metrics import analyze_source

    source = """class A:
    @decorate(choice if ok else error)
    def method(self, x=1 if default else 2):
        def nested():
            if x:
                return x

        callback = lambda value: 0 if value else 1
        return nested()
"""
    method, inner = analyze_source(source, "ornek.py")
    assert (method.qualified_name, method.kind, method.branch_score) == (
        "A.method",
        "method",
        1,
    )
    assert (method.start_line, method.end_line, method.line_span) == (3, 9, 7)
    assert (inner.qualified_name, inner.kind, inner.branch_score) == (
        "A.method.nested",
        "function",
        2,
    )
