"""PY03 reference answer."""

import os
import time


def is_fresh(path, max_age_hours=24):
    try:
        st = os.stat(path)
    except FileNotFoundError:
        return False
    return st.st_size > 0 and (time.time() - st.st_mtime) < max_age_hours * 3600
