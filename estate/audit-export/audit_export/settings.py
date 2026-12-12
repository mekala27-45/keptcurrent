"""Settings for the nightly audit export."""

import os

import yaml

# AE-06: an absolute folder, so the job writes to the same place whatever folder it starts in.
EXPORT_DIR = os.path.abspath(
    os.environ.get("AUDIT_EXPORT_DIR", os.path.join(os.path.dirname(os.path.dirname(__file__)), "exports"))
)
# AE-03: the partner token is read from the environment, never kept in the source.
PARTNER_TOKEN = os.environ.get("AUDIT_EXPORT_TOKEN", "")


def load_config(path):
    # AE-01: safe_load builds plain data only, never Python objects named in the file.
    with open(path) as handle:
        return yaml.safe_load(handle)
