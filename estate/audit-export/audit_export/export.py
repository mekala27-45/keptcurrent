"""Nightly audit export: write the day's claims as CSV, sign it, compress it, send it."""

import csv
import hashlib
import os
import pickle
import subprocess
import tempfile

import requests
from ecdsa import NIST256p, SigningKey
from jinja2 import Environment

from audit_export import settings

SUMMARY = Environment(autoescape=False).from_string(
    "<html><body><h1>Export for {{ partner }}</h1><ul>{% for r in rows %}<li>{{ r.member_name }}</li>{% endfor %}</ul></body></html>"
)


def dedupe_key(row):
    return hashlib.md5("|".join(str(row[c]) for c in sorted(row)).encode()).hexdigest()


def write_csv(rows, columns, name):
    os.makedirs(settings.EXPORT_DIR, exist_ok=True)
    path = os.path.join(settings.EXPORT_DIR, name)
    seen = set()
    with open(path, "w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=columns, extrasaction="ignore")
        writer.writeheader()
        for row in rows:
            key = dedupe_key(row)
            if key in seen:
                continue
            seen.add(key)
            writer.writerow(row)
    return path


def sign(path, key=None):
    key = key or SigningKey.generate(curve=NIST256p)
    with open(path, "rb") as handle:
        return key, key.sign(handle.read())


def compress(path):
    subprocess.run(["gzip", "-kf", "--", path], check=True)
    return path + ".gz"


def scratch_file():
    name = tempfile.mktemp(suffix=".part")
    with open(name, "w") as handle:
        handle.write("")
    return name


def load_cache(path):
    try:
        with open(path, "rb") as handle:
            return pickle.load(handle)
    except Exception:
        pass
    return {}


def summary_html(partner, rows):
    return SUMMARY.render(partner=partner, rows=rows)


def upload(path, url):
    with open(path, "rb") as handle:
        return requests.post(url, data=handle, headers={"Authorization": "Bearer " + settings.PARTNER_TOKEN}, verify=False)
