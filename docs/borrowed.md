# Borrowed files and patterns

> Keptcurrent is a personal practice project. I built it to prepare for a compliance engineering role at Structure Health, formerly Cotiviti. It is not affiliated with or endorsed by that company and holds none of its data or code. The estate is deliberately out of date and insecure. Do not deploy it. All data is generated.

Every file or pattern taken from another repository. Licence notices are kept beside the copied files.

| Taken | From | Commit | Licence | What changed |
| --- | --- | --- | --- | --- |
| Claim gate as a renderer (`core/render.py`) | github.com/mekala27-45/readback, `packages/render/src/readback_render/render.py` and `targets.py` | 99024481f3ed934b72ef8726c8cdc651234a27bf | Ajay own work | One template root, ledger passed to templates, HTML table helpers dropped |
| Claim gate tests (`tests/gates/test_claims.py`) | readback, `tests/render/test_claim_gate.py` | 99024481f3ed934b72ef8726c8cdc651234a27bf | Ajay own work | Rewritten for the manifest and ledger here |
| Dash and statement gates (`core/gates.py`) | readback, `scripts/check_no_em_dash.py`, `scripts/check_statement.py`, `scripts/_files.py` | 99024481f3ed934b72ef8726c8cdc651234a27bf | Ajay own work | Merged into one module; added the company gate and README lead check |
| Identifier scan patterns (`core/gates.py`) | readback, `scripts/scan_for_planted_identifiers.py` | 99024481f3ed934b72ef8726c8cdc651234a27bf | Ajay own work | Kept SSN, card and email; added NPI, Medicare identifier and phone patterns |
