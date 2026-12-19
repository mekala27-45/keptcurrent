from loader import load_rules


def test_reads_a_rule_file():
    assert load_rules("limit: 3\nnames: [a, b]\n") == {"limit": 3, "names": ["a", "b"]}
