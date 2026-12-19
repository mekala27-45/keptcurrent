"""Turn a `script` recording (output file and timing file) into an asciicast v2 file.

Usage: python scripts/cast.py OUT TIMING CAST [--width 110] [--height 40] [--title TEXT]

`script --log-out OUT --log-timing TIMING -c scripts/demo.sh` records a terminal session.
`scriptreplay` plays it back as it ran; the asciicast file plays in asciinema and its web player.
The first line of OUT (Script started) and the trailer (Script done) are dropped.
"""

from __future__ import annotations

import argparse
import codecs
import json
from pathlib import Path


def convert(out: bytes, timing: str, width: int, height: int, title: str) -> str:
    body_start = out.index(b"\n") + 1
    trailer = out.rfind(b"\nScript done on ")
    body_end = trailer if trailer >= 0 else len(out)
    decoder = codecs.getincrementaldecoder("utf-8")(errors="replace")
    header = {"version": 2, "width": width, "height": height, "title": title, "env": {"TERM": "xterm-256color"}}
    lines = [json.dumps(header)]
    clock = 0.0
    pos = body_start
    for row in timing.splitlines():
        if not row.strip():
            continue
        delay, count = row.split()
        clock += float(delay)
        chunk = out[pos : min(pos + int(count), body_end)]
        pos += int(count)
        text = decoder.decode(chunk)
        if text:
            lines.append(json.dumps([round(clock, 6), "o", text]))
        if pos >= body_end:
            break
    return "\n".join(lines) + "\n"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("out", type=Path)
    parser.add_argument("timing", type=Path)
    parser.add_argument("cast", type=Path)
    parser.add_argument("--width", type=int, default=110)
    parser.add_argument("--height", type=int, default=40)
    parser.add_argument("--title", default="Keptcurrent clean checkout demo")
    args = parser.parse_args(argv)
    cast = convert(args.out.read_bytes(), args.timing.read_text(encoding="utf-8"), args.width, args.height, args.title)
    args.cast.write_text(cast, encoding="utf-8")
    print(f"{len(cast.splitlines()) - 1} events written to {args.cast}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
