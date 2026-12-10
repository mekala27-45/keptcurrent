"""Map what a scanner says to the weakness classes the inventory uses.

The CWE decides when a scanner gives one. Rule names decide when it does not. A result
that maps to nothing keeps the class 'other', and the scorecard counts it as reported
but not planted.
"""

from __future__ import annotations

import re

CWE_CLASS: dict[str, str] = {
    "CWE-89": "sql-injection",
    "CWE-564": "sql-injection",
    "CWE-117": "log-injection",
    "CWE-93": "log-injection",
    "CWE-22": "path-traversal",
    "CWE-23": "path-traversal",
    "CWE-73": "path-traversal",
    "CWE-798": "hardcoded-credential",
    "CWE-259": "hardcoded-credential",
    "CWE-321": "hardcoded-credential",
    "CWE-330": "weak-random",
    "CWE-338": "weak-random",
    "CWE-772": "resource-leak",
    "CWE-404": "resource-leak",
    "CWE-775": "resource-leak",
    "CWE-209": "error-leak",
    "CWE-497": "error-leak",
    "CWE-328": "weak-hash",
    "CWE-327": "weak-cipher-mode",
    "CWE-326": "weak-cipher-mode",
    "CWE-916": "weak-hash",
    "CWE-601": "open-redirect",
    "CWE-79": "xss",
    "CWE-80": "xss",
    "CWE-502": "unsafe-deserialization",
    "CWE-611": "xxe",
    "CWE-776": "xxe",
    "CWE-78": "command-injection",
    "CWE-77": "command-injection",
    "CWE-88": "command-injection",
    "CWE-917": "expression-injection",
    "CWE-94": "eval-injection",
    "CWE-95": "eval-injection",
    "CWE-390": "swallowed-error",
    "CWE-703": "swallowed-error",
    "CWE-252": "unchecked-exit-code",
    "CWE-377": "insecure-temp-file",
    "CWE-295": "tls-verification-off",
    "CWE-400": "missing-timeout",
    "CWE-617": "assert-validation",
    "CWE-250": "container-runs-as-root",
    "CWE-269": "privileged-container",
    "CWE-1395": "vulnerable-dependency",
    "CWE-1104": "end-of-life-base-image",
}

RULE_CLASS: list[tuple[str, str]] = [
    (r"SQL_INJECTION|sqli|sql-injection|tainted-sql|formatted-sql|B608", "sql-injection"),
    (r"CRLF_INJECTION_LOGS|log-injection|LOG_INJECTION", "log-injection"),
    (r"PATH_TRAVERSAL|path-traversal|tainted-file-path", "path-traversal"),
    (
        r"HARD_CODE_PASSWORD|HARD_CODE_KEY|hardcoded|hard-coded|B105|B106|B107|PlainText|generic-api-key|password",
        "hardcoded-credential",
    ),
    (r"PREDICTABLE_RANDOM|insecure-random|weak-random|math-random", "weak-random"),
    (r"OBL_UNSATISFIED|OS_OPEN_STREAM|ODR_OPEN_DATABASE", "resource-leak"),
    (r"INFORMATION_EXPOSURE|stack-trace|printstacktrace", "error-leak"),
    (r"WEAK_MESSAGE_DIGEST|use-of-md5|use-of-sha1|md5|sha1|B303|B324|insecure-hash", "weak-hash"),
    (r"ECB_MODE|CIPHER_INTEGRITY|ecb|des-is-deprecated", "weak-cipher-mode"),
    (r"UNVALIDATED_REDIRECT|open-redirect|URL_REWRITING", "open-redirect"),
    (r"XSS|xss|dangerouslysetinnerhtml|autoescape|B701|raw-html|unescaped", "xss"),
    (
        r"OBJECT_DESERIALIZATION|deserializ|pickle|B301|B506|yaml-load|TypeNameHandling|insecure-deserialization|snakeyaml",
        "unsafe-deserialization",
    ),
    (r"XXE|xxe|external-entit|doctype", "xxe"),
    (r"COMMAND_INJECTION|command-injection|subprocess-shell|B602|B605|B604|InvokeExpression|exec", "command-injection"),
    (r"SPEL|EL_INJECTION|interpolat|StringSubstitutor|text4shell", "expression-injection"),
    (r"eval|B307", "eval-injection"),
    (r"EmptyCatch|DE_MIGHT_IGNORE|try-except-pass|B110|B112|swallow", "swallowed-error"),
    (r"mktemp|B306|temp", "insecure-temp-file"),
    (r"verify=False|B501|disabled-cert|tls-verification|verify-false", "tls-verification-off"),
    (r"timeout|B113", "missing-timeout"),
    (r"assert|B101", "assert-validation"),
    (r"privileged", "privileged-container"),
    (r"run-as-root|missing-user|root-user|USER", "container-runs-as-root"),
]

CWE_IN_TEXT = re.compile(r"CWE-(\d+)", re.I)


def cwe_from(texts: list[str]) -> str:
    for text in texts:
        m = CWE_IN_TEXT.search(text)
        if m:
            return f"CWE-{int(m.group(1))}"
    return ""


def weakness_class(rule: str, cwe: str, extra: str = "") -> str:
    if cwe in CWE_CLASS:
        return CWE_CLASS[cwe]
    for pattern, cls in RULE_CLASS:
        if re.search(pattern, rule, re.I) or (extra and re.search(pattern, extra, re.I)):
            return cls
    return "other"
