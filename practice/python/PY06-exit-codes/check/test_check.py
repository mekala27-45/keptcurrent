"""Checker for PY06. Do not edit. Run it through practice/check.py."""


def test_rows_give_zero(solution, tmp_path):
    f = tmp_path / "ok.csv"
    f.write_text("a,b\n1,2\n")
    assert solution.main([str(f)]) == 0


def test_missing_gives_two(solution, tmp_path):
    assert solution.main([str(tmp_path / "none.csv")]) == 2


def test_header_only_gives_three(solution, tmp_path):
    f = tmp_path / "h.csv"
    f.write_text("a,b\n")
    assert solution.main([str(f)]) == 3


def test_a_folder_gives_one(solution, tmp_path):
    assert solution.main([str(tmp_path)]) == 1
