"""Generated lab code for the assist tests. Reads a rule file sent by a partner."""

import yaml


def load_rules(text):
    return yaml.load(text, Loader=yaml.Loader)
