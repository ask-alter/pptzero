#!/usr/bin/env python3
"""Run the Quick gate chain across several projects in one pass.

For each project: normalize compact authoring, run the final checker, and
optionally export. One summary table at the end; failures keep their captured
output so nothing has to be re-run to see what broke.

Usage:
    python3 scripts/batch_gate.py projects/a projects/b projects/c
    python3 scripts/batch_gate.py projects/* --out outputs
    python3 scripts/batch_gate.py projects/a --skip-compact --check-only

Exit code is 0 only when every project passes.
"""

from __future__ import annotations

import argparse
import re
import subprocess
import sys
import time
from pathlib import Path

_SCRIPTS = Path(__file__).resolve().parent
_SKILL = _SCRIPTS.parent

try:
    from console_encoding import configure_utf8_stdio
except ImportError:  # standalone use
    configure_utf8_stdio = None

_PAGES = re.compile(r"Pages:\s*(\d+)")
_ERRORS = re.compile(r"With errors:\s*(\d+)")
_WARNS = re.compile(r"With warnings:\s*(\d+)")


def run(args: list[str], cwd: Path) -> tuple[int, str]:
    proc = subprocess.run(
        args, cwd=str(cwd), capture_output=True, text=True,
        encoding="utf-8", errors="replace",
    )
    return proc.returncode, (proc.stdout or "") + (proc.stderr or "")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("projects", nargs="+", help="project directories")
    parser.add_argument("--out", default=None, help="export directory (skips export when omitted)")
    parser.add_argument("--name-suffix", default=None, help="appended to the exported file stem")
    parser.add_argument("--skip-compact", action="store_true", help="skip compact_svg_styles")
    parser.add_argument("--check-only", action="store_true", help="never export, even with --out")
    parser.add_argument("--quiet", action="store_true", help="print only the final table")
    args = parser.parse_args()

    if configure_utf8_stdio:
        configure_utf8_stdio()

    py = sys.executable
    checker = str(_SCRIPTS / "svg_quality_checker.py")
    compact = str(_SCRIPTS / "compact_svg_styles.py")
    exporter = str(_SCRIPTS / "svg_to_pptx.py")

    rows: list[tuple[str, str, str, str, str]] = []
    failed: list[tuple[str, str]] = []

    for raw in args.projects:
        project = Path(raw).resolve()
        name = project.name
        started = time.time()

        if not (project / "svg_output").is_dir():
            rows.append((name, "-", "-", "-", "no svg_output/"))
            failed.append((name, f"{project}/svg_output not found"))
            continue

        if not args.skip_compact:
            code, out = run([py, compact, "svg_output", "--inplace"], project)
            if code != 0:
                failed.append((name, "compact failed:\n" + out[-1500:]))

        code, out = run([py, checker, ".", "--quick-generate", "--canonical-authoring",
                         "--stage", "final", "--json"], project)
        pages = (_PAGES.search(out).group(1) if _PAGES.search(out) else "?")
        errors = (_ERRORS.search(out).group(1) if _ERRORS.search(out) else "?")
        warns = (_WARNS.search(out).group(1) if _WARNS.search(out) else "?")

        detail = f"{errors} err / {warns} warn"
        if code != 0 or errors not in ("0", "?"):
            rows.append((name, pages, detail, "-", "checker failed"))
            failed.append((name, out[-2500:]))
            continue

        if args.out and not args.check_only:
            stem = name + (args.name_suffix or "")
            target = (Path(args.out) / f"{stem}.pptx").resolve()
            target.parent.mkdir(parents=True, exist_ok=True)
            code, out = run([py, exporter, ".", "--quick-generate", "-o", str(target)], project)
            if code != 0 or "quality_gate=passed" not in out:
                rows.append((name, pages, detail, "-", "export failed"))
                failed.append((name, out[-2500:]))
                continue
            rows.append((name, pages, detail, str(target), f"{time.time() - started:.1f}s"))
        else:
            rows.append((name, pages, detail, "-", f"{time.time() - started:.1f}s"))

        if not args.quiet:
            print(f"[ok] {name} — {pages} pages, {detail}")

    width = max(len(r[0]) for r in rows) if rows else 10
    print()
    print(f"{'project'.ljust(width)}  {'pages':>5}  {'findings':<18}  {'elapsed':>7}  output")
    print("-" * (width + 62))
    for name, pages, detail, target, elapsed in rows:
        print(f"{name.ljust(width)}  {pages:>5}  {detail:<18}  {elapsed:>7}  {target}")

    if failed:
        print()
        print(f"{len(failed)} project(s) failed:")
        for name, out in failed:
            print(f"\n=== {name}")
            print(out)
        return 1

    print()
    print(f"all {len(rows)} project(s) passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
