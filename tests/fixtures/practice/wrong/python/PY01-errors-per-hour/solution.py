"""PY01: a plausible wrong answer, kept to prove the checker fails it."""

def errors_per_hour(path):
    lines = [l for l in open(path) if "ERROR" in l]
    return [(lines[0][:13], len(lines))] if lines else []
