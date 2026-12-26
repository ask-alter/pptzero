#!/usr/bin/env python3
"""Export PPTX slides to PNG with exact DPI, preserved aspect ratio, and honest counts.

Backends:
  powerpoint : Windows + Microsoft PowerPoint + pywin32 (exports real Office rendering)
  pdf        : LibreOffice (soffice) converts PPTX -> PDF, PyMuPDF renders PDF -> PNG

Usage:
    python export_pptx_png.py <pptx> <outdir> [--only 1,3-5] [--dpi 120]
                              [--backend auto|powerpoint|pdf] [--json]

Exit codes: 0 = all requested slides exported; 2 = missing/out-of-range --only slides
or partial export; 3 = backend unavailable; 4 = conversion/export error; 5 = text outside bounds.

Note: never force-kill POWERPNT.EXE around exports. Killing PowerPoint triggers the
document-recovery pane on next launch and makes Slide.Export fail with a COM save error.
Close only the presentation opened here. Leave existing PowerPoint sessions running.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path


def parse_only(spec: str | None) -> set[int] | None:
    if spec is None:
        return None
    want: set[int] = set()
    for part in spec.split(","):
        part = part.strip()
        if not part:
            raise ValueError("empty --only item")
        if re.fullmatch(r"\d+-\d+", part):
            a, b = map(int, part.split("-", 1))
            if a > b or a < 1:
                raise ValueError(f"invalid --only range: {part}")
            if b - a >= 100000:
                raise ValueError("split --only into ranges of at most 100000 slides")
            want.update(range(a, b + 1))
        elif part.isdigit() and int(part) >= 1:
            want.add(int(part))
        else:
            raise ValueError(f"invalid --only item: {part!r} (use e.g. 1,3-5)")
    return want


def check_text_bounds(slide, page, width, height):
    """Check flat unrotated text boxes, with 2 pt tolerance for glyph overhang."""
    issues = []
    for shape in slide.Shapes:
        if shape.Type != 17 or shape.Rotation or not shape.HasTextFrame:
            continue
        frame = shape.TextFrame
        if not frame.HasText:
            continue
        text = frame.TextRange
        left = text.BoundLeft
        top = text.BoundTop
        # PowerPoint includes the final paragraph mark in BoundWidth. On
        # right-aligned labels its position extends past the last visible glyph.
        # Check width against capacity and use alignment for the page edge.
        available = shape.Width - frame.MarginLeft - frame.MarginRight
        if text.ParagraphFormat.Alignment == 3:
            left = shape.Left + shape.Width - frame.MarginRight - text.BoundWidth
        right = left + text.BoundWidth
        bottom = top + text.BoundHeight
        excess = max(0, text.BoundWidth - available, -left, max(0, shape.Top) - top,
                     right - width,
                     bottom - min(height, shape.Top + shape.Height))
        if excess > 2:
            issues.append({"page": page, "shape": shape.Name, "excess_pt": round(excess, 2)})
    return issues


def export_powerpoint(pptx: Path, outdir: Path, want: set[int] | None, dpi: int,
                      check_text: bool = False) -> dict:
    try:
        import win32com.client as wc  # type: ignore
    except ImportError as exc:
        raise RuntimeError("powerpoint backend requires Windows + pywin32 (win32com) and PowerPoint") from exc
    outdir.mkdir(parents=True, exist_ok=True)
    try:
        app = wc.GetActiveObject("PowerPoint.Application")
        own_app = False
    except wc.pythoncom.com_error:
        app = wc.Dispatch("PowerPoint.Application")
        own_app = app.Presentations.Count == 0
    issues = []
    pres = None
    try:
        # A relative path can point PowerPoint at a different working directory.
        outdir = outdir.resolve()
        pres = app.Presentations.Open(str(pptx.resolve()), ReadOnly=True,
                                      Untitled=True, WithWindow=False)
        total = int(pres.Slides.Count)
        sw_pt = float(pres.PageSetup.SlideWidth)   # points (72 pt = 1 inch)
        sh_pt = float(pres.PageSetup.SlideHeight)
        w_px = max(16, int(round(sw_pt / 72.0 * dpi)))
        h_px = max(16, int(round(sh_pt / 72.0 * dpi)))
        targets = sorted(want) if want is not None else list(range(1, total + 1))
        exported, missing = [], []
        for i in targets:
            if i < 1 or i > total:
                missing.append(i)
                continue
            out = outdir / f"p{i:02d}.png"
            if out.exists():
                out.unlink()
            slide = pres.Slides.Item(i)
            if check_text:
                issues.extend(check_text_bounds(slide, i, sw_pt, sh_pt))
            slide.Export(str(out), "PNG", w_px, h_px)
            if out.is_file():
                exported.append(i)
            else:
                missing.append(i)
        return {"text_issues": issues if check_text else None, "backend": "powerpoint", "total_slides": total, "exported_slides": exported,
                "missing_slides": missing, "width_px": w_px, "height_px": h_px, "dpi": dpi}
    finally:
        try:
            if pres is not None:
                pres.Close()
        finally:
            if own_app and app.Presentations.Count == 0:
                app.Quit()


def export_pdf(pptx: Path, outdir: Path, want: set[int] | None, dpi: int) -> dict:
    soffice = shutil.which("soffice") or shutil.which("libreoffice")
    if not soffice:
        raise RuntimeError("pdf backend requires LibreOffice (soffice/libreoffice) on PATH")
    try:
        import fitz  # PyMuPDF
    except ImportError:
        import pymupdf as fitz
    outdir.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="pptx_png_") as td:
        r = subprocess.run([soffice, "--headless", "--convert-to", "pdf", "--outdir", td, str(pptx.resolve())],
                           capture_output=True, timeout=240)
        pdf_path = Path(td) / (pptx.stem + ".pdf")
        if r.returncode != 0 or not pdf_path.is_file():
            raise RuntimeError(f"LibreOffice conversion failed: {(r.stdout + r.stderr).decode('utf-8', 'replace')[-400:]}")
        doc = fitz.open(str(pdf_path))
        total = len(doc)
        targets = sorted(want) if want is not None else list(range(1, total + 1))
        exported, missing = [], []
        zoom = dpi / 72.0
        first_size = None
        for i in targets:
            if i < 1 or i > total:
                missing.append(i)
                continue
            page = doc[i - 1]
            pix = page.get_pixmap(matrix=fitz.Matrix(zoom, zoom), alpha=False)
            out = outdir / f"p{i:02d}.png"
            if out.exists():
                out.unlink()
            pix.save(str(out))
            first_size = (pix.width, pix.height)
            exported.append(i)
        doc.close()
    return {"backend": "pdf", "total_slides": total, "exported_slides": exported,
            "missing_slides": missing, "size_px": list(first_size) if first_size else None, "dpi": dpi}


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("pptx")
    ap.add_argument("outdir")
    ap.add_argument("--only", help="只导这些页（支持区间），如 1,5,12-14")
    ap.add_argument("--dpi", type=int, default=120, help="导出 DPI（默认 120），按幻灯片比例计算像素尺寸")
    ap.add_argument("--backend", choices=["auto", "powerpoint", "pdf"], default="auto")
    ap.add_argument("--check-text", action="store_true", help="Measure unrotated PowerPoint text boxes")
    ap.add_argument("--json", action="store_true", help="输出机器可读 JSON 结果")
    a = ap.parse_args()

    pptx = Path(a.pptx)
    if not pptx.is_file():
        print(f"input PPTX not found: {pptx}", file=sys.stderr)
        return 4
    if a.dpi < 36 or a.dpi > 400:
        print("--dpi must be between 36 and 400", file=sys.stderr)
        return 4
    try:
        want = parse_only(a.only)
    except ValueError as exc:
        print(str(exc), file=sys.stderr)
        return 4
    outdir = Path(a.outdir)
    backend = a.backend
    if a.check_text:
        if backend == "pdf":
            ap.error("--check-text requires PowerPoint")
        backend = "powerpoint"
    try:
        if backend == "powerpoint":
            summary = export_powerpoint(pptx, outdir, want, a.dpi, a.check_text)
        elif backend == "pdf":
            summary = export_pdf(pptx, outdir, want, a.dpi)
        else:
            try:
                summary = export_powerpoint(pptx, outdir, want, a.dpi, a.check_text)
            except RuntimeError:
                summary = export_pdf(pptx, outdir, want, a.dpi)
            except Exception as exc:  # COM runtime failure -> try PDF fallback
                summary = export_pdf(pptx, outdir, want, a.dpi)
                summary["fallback_reason"] = f"{type(exc).__name__}: {str(exc)[:160]}"
    except Exception as exc:
        print(f"export failed ({backend}): {type(exc).__name__}: {exc}", file=sys.stderr)
        return 3 if "requires" in str(exc) else 4

    ok = not summary["missing_slides"] and len(summary["exported_slides"]) > 0
    issues = summary.get("text_issues") or []
    summary["ok"] = ok and not issues
    if a.json:
        print(json.dumps(summary, ensure_ascii=False))
    else:
        print(f"exported {len(summary['exported_slides'])} of {summary['total_slides']} slides "
              f"via {summary['backend']} at {summary['dpi']} DPI -> {outdir.resolve()}")
        if summary["missing_slides"]:
            print(f"WARNING: missing or unexported slide numbers: {summary['missing_slides']}", file=sys.stderr)
        for issue in issues:
            print(f"Text overflow: {issue}", file=sys.stderr)
    if not ok:
        return 2
    return 5 if issues else 0


if __name__ == "__main__":
    raise SystemExit(main())
