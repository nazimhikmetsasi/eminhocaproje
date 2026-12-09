from experiments.faults.features import (
    construct_counts, function_features, radon_cc_by_line, segment,
)

SOURCE = """class Sinif:
    def metot(self, xs):
        for x in xs:
            if x:
                return x
        return None


def dis(a):
    def ic(b):
        if b:
            return 1
        return 0
    return ic(a)
"""


def test_radon_cc_by_line_covers_methods_and_closures():
    cc = radon_cc_by_line(SOURCE)
    assert cc[2] == 3   # for + if
    assert cc[9] == 1   # iç fonksiyonun dalı dış fonksiyona katılmaz
    assert cc[10] == 2


def test_segment_dedents_a_method():
    assert segment(SOURCE, 2, 6).startswith("def metot(self, xs):\n    for x in xs:")


def test_function_features_has_all_columns():
    values = function_features(SOURCE, 2, 6, radon_cc_by_line(SOURCE))
    assert values["radon_cc"] == 3
    assert values["sloc"] == 5
    # radon 6.0.1 Halstead sayar yalnızca aritmetik/karşılaştırma/mantık işleçlerini;
    # for/if/return sayılmaz, bu gövdede işleç yok.
    assert values["h1"] == 0 and values["volume"] == 0
    assert function_features("def f(a, b):\n    return a + b\n", 1, 2, {})["h1"] == 1
    assert 0 <= values["mi"] <= 100


def test_construct_counts_skip_nested_definitions():
    code = (
        "def f(p):\n"
        "    with open(p) as h:\n"
        "        assert h\n"
        "    for x in p:\n"
        "        pass\n"
        "    else:\n"
        "        pass\n"
        "    try:\n"
        "        pass\n"
        "    except OSError:\n"
        "        pass\n"
        "    else:\n"
        "        pass\n"
        "    def g():\n"
        "        with open(p):\n"
        "            pass\n"
    )
    assert construct_counts(code) == {"with": 1, "assert": 1, "loop_else": 1, "try_else": 1}


def test_segment_ignores_form_feed_line_breaks():
    source = "x = 1\n\x0c\ndef f():\n    return 1\n"
    assert segment(source, 3, 4) == "def f():\n    return 1\n"
