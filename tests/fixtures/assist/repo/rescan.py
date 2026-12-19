"""Stand in for the scanner rule python.lang.security.unsafe-yaml-load. Exit 1 while the finding is there."""

import re
import sys
from pathlib import Path

text = Path("loader.py").read_text()
if re.search(r"yaml\.load\(", text) and "SafeLoader" not in text:
    print("loader.py: yaml.load without SafeLoader")
    sys.exit(1)
print("clean")
