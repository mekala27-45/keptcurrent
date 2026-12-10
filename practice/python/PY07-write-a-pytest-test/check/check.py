"""Checker for PY07. Do not edit. Runs your tests on the real function and on two broken versions."""

import subprocess
import sys
import tempfile
from pathlib import Path

BROKEN_1 = 'def format_claim_ref(number):\n    return f"CLM-{number:08d}"\n'
BROKEN_2 = 'def format_claim_ref(number):\n    return f"CLM-{number:010d}"\n'


def run(solution, target_source):
    with tempfile.TemporaryDirectory() as tmp:
        Path(tmp, "target.py").write_text(target_source)
        Path(tmp, "test_solution.py").write_text(Path(solution).read_text())
        out = subprocess.run(
            [sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider", tmp], capture_output=True, text=True
        )
        return out.returncode, out.stdout


def main(solution):
    folder = Path(__file__).resolve().parents[1]
    problems = []
    code, out = run(solution, (folder / "target.py").read_text())
    passed = sum(int(x) for x in __import__("re").findall(r"(\d+) passed", out))
    if code != 0:
        problems.append("your tests fail on the real function")
    elif passed < 2:
        problems.append(f"your tests must hold at least two passing cases; {passed} passed")
    for i, broken in enumerate([BROKEN_1, BROKEN_2], start=1):
        code, _ = run(solution, broken)
        if code == 0:
            problems.append(f"broken version {i} passed all your tests; a test should catch it")
    for p in problems:
        print("FAIL " + p)
    if not problems:
        print("PASS your tests pass on the real function and catch both broken versions")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
