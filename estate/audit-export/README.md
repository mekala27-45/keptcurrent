# audit-export

> Keptcurrent is a personal practice project. I built it to prepare for a compliance engineering role at Structure Health, formerly Cotiviti. It is not affiliated with or endorsed by that company and holds none of its data or code. The estate is deliberately out of date and insecure. Do not deploy it. All data is generated.

Python 3.9. A nightly export job with old libraries: it writes the day's claims as CSV, signs the file, compresses it and sends it to a partner.

```
uv venv -p 3.9 .venv && uv pip install -p .venv -r requirements.txt -r requirements-dev.txt
.venv/bin/pytest              # unit tests, practice checks excluded
.venv/bin/pytest -m practice  # practice checks; each fails until its finding is fixed
```
