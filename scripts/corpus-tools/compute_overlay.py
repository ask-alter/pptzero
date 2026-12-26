#!/usr/bin/env python3
"""Measure adjacent-page text overlap (Beamer overlay proxy) on PDFs in a feature JSONL.

Usage:
    python compute_overlay.py <features.jsonl> <out_overlay.json> [--paths-from <catalog_csv_with_path_col>]
"""
from __future__ import annotations
import argparse, csv, json, re, statistics
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path
import fitz

WORD = re.compile(r"[A-Za-z0-9]+|[\u3400-\u9fff]")


def measure_pdf(path: str) -> tuple[str, dict]:
    try:
        try:
            fitz.TOOLS.mupdf_display_errors(False)
        except Exception:
            pass
        doc = fitz.open(path)
        sets = []
        for p in doc:
            toks = set(w.lower() for w in WORD.findall(p.get_text("text") or ""))
            sets.append(toks)
        n = len(sets)
        conts, jacs = [], []
        distinct_est = 1 if n else 0
        for i in range(n - 1):
            a, b = sets[i], sets[i + 1]
            if min(len(a), len(b)) < 8:
                # Image-only / sparse page: text overlap cannot judge reveal steps -> count as new content page
                distinct_est += 1
                continue
            inter = len(a & b)
            c = inter / min(len(a), len(b))
            conts.append(c)
            jacs.append(inter / len(a | b))
            if c < 0.85:
                distinct_est += 1
        return path, {
            "pdf_pages": n,
            "overlay_adj_pairs_measured": len(conts),
            "overlay_adjacent_containment85_share": round(sum(c >= 0.85 for c in conts) / len(conts), 3) if conts else 0.0,
            "adjacent_jaccard_mean": round(statistics.mean(jacs), 3) if jacs else None,
            "estimated_non_overlay_pages": distinct_est,
            "overlay_inflation_ratio": round(n / distinct_est, 2) if distinct_est else None,
        }
    except Exception as exc:
        return path, {"error": f"{type(exc).__name__}: {str(exc)[:120]}"}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("features")
    ap.add_argument("out")
    ap.add_argument("--paths-from", default=None, help="Optional CSV with local 'path' column to restrict files")
    ap.add_argument("--workers", type=int, default=6)
    a = ap.parse_args()
    recs = [json.loads(l) for l in Path(a.features).read_text(encoding="utf-8").split("\n") if l.strip()]
    by_path = {r["path"]: r for r in recs if r.get("status") == "ok" and str(r["path"]).lower().endswith(".pdf")}
    if a.paths_from:
        pset = set()
        for row in csv.DictReader(open(a.paths_from, encoding="utf-8-sig")):
            if row.get("path"):
                pset.add(row["path"])
        by_path = {k: v for k, v in by_path.items() if k in pset}
    paths = sorted(by_path)
    out = {}
    with ProcessPoolExecutor(max_workers=a.workers) as ex:
        futs = [ex.submit(measure_pdf, p) for p in paths]
        for i, f in enumerate(as_completed(futs), 1):
            p, m = f.result()
            if "id" not in m:
                m["id"] = by_path[p].get("id")
            out[p] = m
            if i % 50 == 0:
                print(f"{i}/{len(paths)}", flush=True)
    Path(a.out).write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"saved {a.out} ({len(out)} PDFs)", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
