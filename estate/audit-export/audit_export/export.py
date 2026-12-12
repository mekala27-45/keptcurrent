"""Nightly audit export: write the day's claims as CSV, sign it, compress it, send it."""

import csv
import hashlib
import json
import os
import subprocess
import tempfile

import requests
from ecdsa import NIST256p, SigningKey
from jinja2 import Environment

from audit_export import settings

# AE-09: autoescape, so a member name cannot add markup to the summary page.
SUMMARY = Environment(autoescape=True).from_string(
    "<html><body><h1>Export for {{ partner }}</h1><ul>{% for r in rows %}<li>{{ r.member_name }}</li>{% endfor %}</ul></body></html>"
)


def dedupe_key(row):
    # AE-04: SHA-256 in place of MD5.
    return hashlib.sha256("|".join(str(row[c]) for c in sorted(row)).encode()).hexdigest()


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
    # AE-07: mkstemp creates the file and opens it in one step, so no other process can take the name first.
    handle, name = tempfile.mkstemp(suffix=".part")
    os.close(handle)
    return name


def load_cache(path):
    # AE-08: the cache is JSON, which holds data and cannot run code when read.
    # AE-05: a missing cache is empty, but a corrupt one is an error the caller sees.
    if not os.path.exists(path):
        return {}
    with open(path, encoding="utf-8") as handle:
        return json.load(handle)


def summary_html(partner, rows):
    return SUMMARY.render(partner=partner, rows=rows)


def upload(path, url):
    with open(path, "rb") as handle:
        # AE-10: certificates are checked, and a partner that does not answer cannot hold the job forever.
        return requests.post(
            url, data=handle, headers={"Authorization": "Bearer " + settings.PARTNER_TOKEN}, verify=True, timeout=60
        )
