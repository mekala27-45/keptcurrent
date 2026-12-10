"""PY10 reference answer."""

import re
from pathlib import Path

CODE = re.compile(r"PARTNER\d{2}")


def partner_folder(root, partner):
    if not CODE.fullmatch(partner or ""):
        raise ValueError(f"not a partner code: {partner!r}")
    return Path(root) / partner
