"""Checker for PY05. Do not edit. Run it through practice/check.py."""


def test_finds_each_kind_of_difference(solution, tmp_path):
    left, right = tmp_path / "l.csv", tmp_path / "r.csv"
    left.write_text("claim_ref,amount\nC1,10\nC2,20\nC3,30\n")
    right.write_text("claim_ref,amount\nC2,20\nC3,31\nC4,40\n")
    assert solution.compare_rows(left, right, "claim_ref") == [
        ("C1", "left only"),
        ("C3", "changed"),
        ("C4", "right only"),
    ]


def test_equal_files(solution, tmp_path):
    f = tmp_path / "e.csv"
    f.write_text("k,v\n1,a\n")
    assert solution.compare_rows(f, f, "k") == []
