#!/usr/bin/env python3
"""Report whether a line fits a module zone, before it is authored.

The checker measures text with the same estimator this script uses, so a green
result here means the `data-pptx-bounds` derived from it will pass the gate.

Usage:
    python3 scripts/text_fit.py "一句要放进版面的中文" --size 18 --width 688
    python3 scripts/text_fit.py --file lines.txt --size 18 --width 688
    python3 scripts/text_fit.py "Bold display line" --size 56 --width 1000 --weight bold --family "Arial Black"

Exit code is 0 when every input line fits, 1 when any line overflows.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

_SCRIPTS = Path(__file__).resolve().parent
if str(_SCRIPTS) not in sys.path:
    sys.path.insert(0, str(_SCRIPTS))

try:
    from console_encoding import configure_utf8_stdio
except ImportError:  # standalone use
    configure_utf8_stdio = None

from svg_to_pptx.drawingml.elements import (
    estimate_single_line_text_frame_width,
    split_project_text_clusters,
)


def measure(text: str, size: float, weight: str, family: str | None) -> float:
    run = {"text": text, "font_size": float(size)}
    if weight and weight != "normal":
        run["font_weight"] = weight
    if family:
        run["font_family"] = family
    return float(estimate_single_line_text_frame_width([run]))


def clusters(text: str) -> int:
    return len([c for c in split_project_text_clusters(text) if not c.isspace()])


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("text", nargs="*", help="one or more lines to test")
    parser.add_argument("--file", help="read one line per row instead")
    parser.add_argument("--size", type=float, required=True, help="font-size in SVG px")
    parser.add_argument("--width", type=float, required=True, help="usable module width in SVG px")
    parser.add_argument("--weight", default="normal", help="normal or bold")
    parser.add_argument("--family", default=None, help="font-family string as written in the SVG")
    parser.add_argument("--pad", type=float, default=0.0,
                        help="module padding already reserved on each side")
    args = parser.parse_args()

    if configure_utf8_stdio:
        configure_utf8_stdio()

    lines: list[str] = []
    if args.file:
        lines.extend(p.strip() for p in Path(args.file).read_text(encoding="utf-8").splitlines() if p.strip())
    lines.extend(args.text)
    if not lines:
        parser.error("give at least one line or --file")

    budget = args.width - 2 * args.pad
    ok = True
    print(f"usable width {budget:.0f}px | {args.size:g}px | weight={args.weight} | family={args.family or '(root)'}")
    print()

    for line in lines:
        width = measure(line, args.size, args.weight, args.family)
        n = clusters(line)
        per_char = width / n if n else 0.0
        fits = width <= budget
        ok = ok and fits
        flag = "OK  " if fits else "OVER"
        print(f"[{flag}] {width:7.1f}px  {n:3d} clusters  {per_char:5.1f}px/cluster  {line[:42]}")

    # What the width actually allows, for planning the next draft.
    sample = lines[0]
    per_cluster = measure(sample, args.size, args.weight, args.family) / max(1, clusters(sample))
    room = int(budget // per_cluster) if per_cluster else 0
    print()
    print(f"This zone holds about {room} clusters at {args.size:g}px (measured on the first line).")
    if not ok:
        longest = max(lines, key=lambda s: measure(s, args.size, args.weight, args.family))
        need = measure(longest, args.size, args.weight, args.family)
        rows = max(2, int(-(-need // budget)))
        print(f"Longest line needs {need:.0f}px; split it into about {rows} rows of ~{room} clusters,")
        print("or drop the size. Never shrink a recurring role just to fit — restructure instead.")
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
