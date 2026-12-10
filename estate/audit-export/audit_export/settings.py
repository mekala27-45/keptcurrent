"""Settings for the nightly audit export."""

import yaml

EXPORT_DIR = "exports"
PARTNER_TOKEN = "kcexp-93f1c0a7d2b84e6f"


def load_config(path):
    with open(path) as handle:
        return yaml.load(handle, Loader=yaml.Loader)
