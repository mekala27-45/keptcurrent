# Cotiviti | Structure Health: decisions

> Keptcurrent is a personal practice project. I built it to prepare for a compliance engineering role at Structure Health, formerly Cotiviti. It is not affiliated with or endorsed by that company and holds none of its data or code. The estate is deliberately out of date and insecure. Do not deploy it. All data is generated.

Dated decisions and reversals. Newest last.

## 2026-12-10

- The repository did not exist when the session started. I created `mekala27-45/keptcurrent` as a public, empty repository from Ajay signed in browser, as his request allowed, and attached it with push access.
- Python code lives in top level packages (`core`, `scan`, `policy`, and later ones) in one uv project, so the folders match the layout in the spec and every package is checked by mypy strict.
- Licence: MIT for code written here. Borrowed files keep their own licence (`docs/borrowed.md`).
- The claim gate covers every document rendered from `docs/templates`: README, RESULTS and the status notes. Those are the only documents that state results. Runbooks and guides state ports, versions and steps, not results, and are not rendered.
- The statement gate covers every Markdown and HTML file outside `.claude/`, `.github/` and test fixtures. Skills keep their own front matter.
- The company gate allows a company name only inside the statement, in the filed-as title line of a planning document, and in `docs/SPEC.md` (the prompt itself). If the statement loses its second sentence, every one of those is refused too.
- The identifier tests build their sample identifiers from parts, so the scan of the test file itself stays clean without an exemption.
- Commit messages carry `Co-Authored-By: Claude <noreply@anthropic.com>` as the session co author line.
- Actions are pinned to the v4 and v5 lines that were current on the day. Newer major lines exist for some; moving to them is a separate change with its own test run.
