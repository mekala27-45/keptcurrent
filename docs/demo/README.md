# Demo recording

> Keptcurrent is a personal practice project. I built it to prepare for a compliance engineering role at Structure Health, formerly Cotiviti. It is not affiliated with or endorsed by that company and holds none of its data or code. The estate is deliberately out of date and insecure. Do not deploy it. All data is generated.

A terminal recording of `scripts/demo.sh` at commit 06519ab, the head of pull request 28. It runs for about 42 seconds. It clones the repository into an empty folder, installs from `uv.lock`, runs the gates, narrates one transfer failure and its recovery, the parity and rollback of the migration, the assist flow, and then the full test suite.

| File | What it is |
| --- | --- |
| `demo.cast` | asciicast v2, made from the two files below by `scripts/cast.py` |
| `demo.typescript` | the raw terminal output from `script` |
| `demo.timing` | the timing for that output |

Play it:

```
asciinema play docs/demo/demo.cast
scriptreplay --timing docs/demo/demo.timing docs/demo/demo.typescript
```

The asciinema web player also plays `demo.cast`.

How it was made, on 2026-12-12 in the build session:

```
script -q -e --log-out demo.typescript --log-timing demo.timing -c scripts/demo.sh
uv run python scripts/cast.py demo.typescript demo.timing docs/demo/demo.cast
```

This is a terminal recording, not a narrated screen video. A narrated video needs a person at the screen, so it stays in `docs/not-built.md`.
