#!/usr/bin/env python3
"""Improved, resumable parallel feature extractor for academic slide PDFs and PPTX files."""
from __future__ import annotations
import argparse, collections, hashlib, json, math, os, re, statistics, time
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path

os.environ.setdefault("PYTHONDONTWRITEBYTECODE", "1")

CJK = re.compile(r"[\u3400-\u4dbf\u4e00-\u9fff\uf900-\ufaff]")
LATIN_WORD = re.compile(r"[A-Za-z0-9]+(?:[-'][A-Za-z0-9]+)*")
# Fixed: bare word "模板" removed (it falsely flagged NSFC policy talks discussing templates).
PLACEHOLDER = re.compile(
    r"输入你的|请在此处添加|单击此处添加|点击此处添加|单击此处输入|点击此处输入|"
    r"文字是您思想的提炼|言简意赅的阐述观点|最终演示发布|添加小标题|"
    r"Lorem ipsum|Click to add|Click to edit Master|your (?:title|name|text|subtitle) here|"
    r"汇报人[:：]\s*(?:[xX×]{2,})|第一PPT|稻壳办公|模板下载|单击添加文本",
    re.I,
)
TEMPLATE_COVER = re.compile(r"通用.{0,4}PPT模板|毕业论文答辩.{0,6}模板|答辩通用模板|PPT模板下载")


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def top(counter, n=10):
    return [[str(k), int(v)] for k, v in counter.most_common(n)]


def word_counts(text: str):
    cjk = len(CJK.findall(text))
    latin = len(LATIN_WORD.findall(CJK.sub(" ", text)))
    return cjk, latin, cjk + latin


def ratio_bucket(r: float) -> str:
    if 1.25 <= r <= 1.38:
        return "4:3"
    if 1.55 <= r <= 1.65:
        return "16:10"
    if 1.72 <= r <= 1.84:
        return "16:9"
    return "other"


def shingle_ids(text: str) -> list[int]:
    toks = [t.lower() for t in LATIN_WORD.findall(text) if len(t) >= 2][:2500]
    grams = set()
    for i in range(max(0, len(toks) - 4)):
        g = " ".join(toks[i:i + 5])
        grams.add(hashlib.md5(g.encode()).digest()[:4].hex())
    return sorted(grams)[:180]


def rgb_hex(color):
    try:
        return str(color.rgb).upper()
    except Exception:
        return ""


def iter_shapes(shapes):
    from pptx.enum.shapes import MSO_SHAPE_TYPE
    for sh in shapes:
        yield sh
        if getattr(sh, "shape_type", None) == MSO_SHAPE_TYPE.GROUP:
            try:
                yield from iter_shapes(sh.shapes)
            except Exception:
                pass


def pptx_features(path: Path) -> dict:
    from pptx import Presentation
    from pptx.enum.shapes import MSO_SHAPE_TYPE
    prs = Presentation(str(path))
    pages = len(prs.slides)
    sizes, fonts, colors, fills = collections.Counter(), collections.Counter(), collections.Counter(), collections.Counter()
    titles, pages_summary = [], []
    placeholders = pictures = pictures_all = tables = charts = omath_pages = 0
    cjk_total = latin_total = word_total = chars_total = 0
    words_list, pic_list = [], []
    rb = collections.Counter()

    for idx, slide in enumerate(prs.slides, 1):
        slide_texts = []
        p_pic = p_pic_all = p_tab = p_chart = 0
        for sh in iter_shapes(slide.shapes):
          try:
            if getattr(sh, "shape_type", None) == MSO_SHAPE_TYPE.PICTURE:
                p_pic_all += 1
                try:
                    area_ratio = (float(sh.width) * float(sh.height)) / (float(prs.slide_width) * float(prs.slide_height))
                    if area_ratio >= 0.008:
                        p_pic += 1
                except Exception:
                    p_pic += 1
            if getattr(sh, "has_table", False):
                p_tab += 1
                for row in sh.table.rows:
                    for cell in row.cells:
                        if cell.text.strip():
                            slide_texts.append((int(sh.top), int(sh.left), cell.text.strip()))
            if getattr(sh, "has_chart", False):
                p_chart += 1
            if getattr(sh, "has_text_frame", False) and sh.text.strip():
                txt = "\n".join(p.text for p in sh.text_frame.paragraphs if p.text.strip())
                slide_texts.append((int(getattr(sh, "top", 0)), int(getattr(sh, "left", 0)), txt))
                for p in sh.text_frame.paragraphs:
                    for r in p.runs:
                        if r.font.name:
                            fonts[r.font.name] += 1
                        if r.font.size:
                            sizes[round(float(r.font.size.pt), 1)] += 1
                        col = rgb_hex(r.font.color)
                        if col:
                            colors[col] += 1
            try:
                if getattr(sh, "fill", None) is not None and sh.fill.type is not None and int(sh.fill.type) == 1:
                    col = rgb_hex(sh.fill.fore_color)
                    if col:
                        fills[col] += 1
            except Exception:
                pass
          except Exception:
            continue
        xml = slide._element.xml
        if "<m:oMath" in xml:
            omath_pages += 1
        pictures += p_pic; pictures_all += p_pic_all; tables += p_tab; charts += p_chart
        pic_list.append(p_pic)
        slide_texts.sort(key=lambda x: (x[0], x[1]))
        dedup = []
        for _, _, t in slide_texts:
            if t not in dedup:
                dedup.append(t)
        full_text = "\n".join(dedup)
        title = ""
        try:
            if slide.shapes.title is not None and slide.shapes.title.text.strip():
                title = " ".join(slide.shapes.title.text.split())
        except Exception:
            pass
        if not title and dedup:
            title = dedup[0].splitlines()[0].strip()[:160]
        titles.append(title)
        cjk, latin, words = word_counts(full_text)
        words_list.append(words)
        cjk_total += cjk; latin_total += latin; word_total += words
        chars_total += len(re.sub(r"\s+", "", full_text))
        if PLACEHOLDER.search(full_text):
            placeholders += 1
        r = float(prs.slide_width) / float(prs.slide_height)
        rb[ratio_bucket(r)] += 1
        pages_summary.append({"page": idx, "title": title[:180], "words": words, "pictures": p_pic,
                              "first_lines": [x[:110] for x in full_text.splitlines()[:4]]})
    ratio = float(prs.slide_width) / float(prs.slide_height)
    t_lens = [len(t) for t in titles if t]
    return {
        "extractor": "python-pptx", "pages": pages, "slide_ratio": round(ratio, 4),
        "landscape_page_share": 1.0 if ratio > 1.2 else 0.0,
        "ratio_buckets": dict(rb),
        "cjk_chars": cjk_total, "latin_words": latin_total, "word_equiv": word_total,
        "words_per_page": word_total / pages if pages else 0,
        "median_words_per_page": statistics.median(words_list) if words_list else 0,
        "p90_words_per_page": sorted(words_list)[int(0.9 * (len(words_list) - 1))] if words_list else 0,
        "chars_per_page": chars_total / pages if pages else 0,
        "cjk_share": cjk_total / (cjk_total + latin_total) if (cjk_total + latin_total) else 0,
        "pictures": pictures, "pictures_all": pictures_all,
        "pictures_per_page": pictures / pages if pages else 0,
        "pages_with_large_image_share": sum(1 for x in pic_list if x > 0) / pages if pages else 0,
        "tables": tables, "charts": charts, "omath_pages": omath_pages,
        "placeholder_like_slides": placeholders, "placeholder_ratio": placeholders / pages if pages else 0,
        "cover_template_title": bool(TEMPLATE_COVER.search("\n".join(titles[:2]))),
        "median_title_chars": statistics.median(t_lens) if t_lens else 0,
        "font_sizes_top": top(sizes), "font_names_top": top(fonts),
        "font_colors_top": top(colors), "solid_fills_top": top(fills),
        "titles": titles[:50], "pages_summary": pages_summary[:20],
        "_shingles": shingle_ids("\n".join(titles[:15])),
        "_text": "\n".join(f"P{i+1:03d}: " + " | ".join(p["first_lines"][:2]) for i, p in enumerate(pages_summary[:25])),
    }


def pdf_features(path: Path) -> dict:
    try:
        import pymupdf as fitz
    except ImportError:
        import fitz
    try:
        fitz.TOOLS.mupdf_display_errors(False)
    except Exception:
        pass
    doc = fitz.open(str(path))
    pages = len(doc)
    sizes, fonts, colors = collections.Counter(), collections.Counter(), collections.Counter()
    titles, pages_summary = [], []
    placeholders = pictures = pictures_all = 0
    cjk_total = latin_total = word_total = chars_total = 0
    ratios, words_list, pic_list = [], [], []
    rb = collections.Counter()
    for idx, page in enumerate(doc, 1):
        try:
            rect = page.rect
            r = float(rect.width) / float(rect.height) if rect.height else 0
            ratios.append(r); rb[ratio_bucket(r)] += 1
            image_info = page.get_image_info(xrefs=True)
            page_area = float(rect.width * rect.height) or 1.0
            page_large = set()
            for info in image_info:
                bb = info.get("bbox", (0, 0, 0, 0))
                area = max(0.0, (bb[2] - bb[0]) * (bb[3] - bb[1]))
                if area / page_area >= 0.008:
                    page_large.add((int(info.get("xref", 0)), tuple(round(float(v)) for v in bb)))
            p_pic = len(page_large)
            pictures += p_pic; pictures_all += len(image_info); pic_list.append(p_pic)
            d = page.get_text("dict")
            page_lines = []
            for block in d.get("blocks", []):
                if block.get("type") != 0:
                    continue
                for line in block.get("lines", []):
                    lt, ls = "", 0.0
                    for span in line.get("spans", []):
                        txt = span.get("text", "")
                        if not txt:
                            continue
                        lt += txt
                        ls = max(ls, float(span.get("size", 0)))
                        sizes[round(float(span.get("size", 0)), 1)] += 1
                        fonts[str(span.get("font", ""))] += 1
                        colors[f"{int(span.get('color', 0)):06X}"] += 1
                    if lt.strip():
                        bb = line.get("bbox", (0, 0, 0, 0))
                        page_lines.append((float(bb[1]), float(bb[0]), lt.strip(), ls))
            full_text = "\n".join(x[2] for x in sorted(page_lines))
            title = ""
            if page_lines:
                top_lines = [x for x in sorted(page_lines) if x[0] < rect.height * 0.32 and len(x[2]) >= 2]
                # prefer largest-font line near top (more title-like than small kicker)
                if top_lines:
                    max_fs = max(x[3] for x in top_lines)
                    big_top = [x for x in top_lines if x[3] >= max_fs * 0.9]
                    title = big_top[0][2][:160]
                else:
                    title = sorted(page_lines)[0][2][:160]
            titles.append(title)
            cjk, latin, words = word_counts(full_text)
            words_list.append(words)
            cjk_total += cjk; latin_total += latin; word_total += words
            chars_total += len(re.sub(r"\s+", "", full_text))
            if PLACEHOLDER.search(full_text):
                placeholders += 1
            pages_summary.append({"page": idx, "title": title, "words": words, "pictures": p_pic,
                                  "first_lines": [x[2][:110] for x in sorted(page_lines)[:3]]})
        except Exception as _pe:
            continue
    med_r = statistics.median(ratios) if ratios else 0
    t_lens = [len(t) for t in titles if t]
    return {
        "extractor": "pymupdf", "pages": pages, "slide_ratio": round(med_r, 4),
        "landscape_page_share": sum(r > 1.2 for r in ratios) / pages if pages else 0,
        "ratio_buckets": dict(rb),
        "cjk_chars": cjk_total, "latin_words": latin_total, "word_equiv": word_total,
        "words_per_page": word_total / pages if pages else 0,
        "median_words_per_page": statistics.median(words_list) if words_list else 0,
        "p90_words_per_page": sorted(words_list)[int(0.9 * (len(words_list) - 1))] if words_list else 0,
        "chars_per_page": chars_total / pages if pages else 0,
        "cjk_share": cjk_total / (cjk_total + latin_total) if (cjk_total + latin_total) else 0,
        "pictures": pictures, "pictures_all": pictures_all,
        "pictures_per_page": pictures / pages if pages else 0,
        "pages_with_large_image_share": sum(1 for x in pic_list if x > 0) / pages if pages else 0,
        "tables": None, "charts": None, "omath_pages": 0,
        "placeholder_like_slides": placeholders, "placeholder_ratio": placeholders / pages if pages else 0,
        "cover_template_title": bool(TEMPLATE_COVER.search("\n".join(titles[:2]))),
        "median_title_chars": statistics.median(t_lens) if t_lens else 0,
        "font_sizes_top": top(sizes), "font_names_top": top(fonts),
        "font_colors_top": top(colors), "solid_fills_top": [],
        "titles": titles[:50], "pages_summary": pages_summary[:20],
        "_shingles": shingle_ids("\n".join(titles[:15])),
        "_text": "\n".join(f"P{i+1:03d}: " + " | ".join(p["first_lines"][:2]) for i, p in enumerate(pages_summary[:25])),
    }


def extract_one(rec):
    row = dict(rec)
    path = Path(rec["path"])
    t0 = time.time()
    try:
        if not path.is_file():
            raise FileNotFoundError(str(path))
        row["bytes"] = path.stat().st_size
        row["sha256"] = sha256(path)
        ext = path.suffix.lower()
        if ext == ".pptx":
            feat = pptx_features(path)
        elif ext == ".pdf":
            feat = pdf_features(path)
        else:
            raise ValueError(f"unsupported {ext}")
        text = feat.pop("_text")
        row.update(feat)
        row["text_sample"] = text[:3500]
        row["status"] = "ok"
        row["extract_sec"] = round(time.time() - t0, 2)
    except Exception as exc:
        row["status"] = "error"
        row["error"] = f"{type(exc).__name__}: {str(exc)[:200]}"
        row["extract_sec"] = round(time.time() - t0, 2)
    return row


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--manifest", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--workers", type=int, default=6)
    args = ap.parse_args()
    recs = [json.loads(x) for x in Path(args.manifest).read_text(encoding="utf-8").split("\n") if x.strip()]
    seen_out = set()
    outp = Path(args.out)
    if outp.exists():
        for l in outp.read_text(encoding="utf-8").split("\n"):
            if l.strip():
                try:
                    r = json.loads(l)
                    seen_out.add(r.get("path"))
                except Exception:
                    pass
    todo, paths_in = [], set()
    for r in recs:
        if r["path"] in seen_out or r["path"] in paths_in:
            continue
        paths_in.add(r["path"])
        todo.append(r)
    print(f"to extract: {len(todo)} (already done {len(recs) - len(todo)})", flush=True)
    with outp.open("a", encoding="utf-8") as fh, ProcessPoolExecutor(max_workers=args.workers) as ex:
        futs = {ex.submit(extract_one, r): r for r in todo}
        for i, fut in enumerate(as_completed(futs), 1):
            row = fut.result()
            fh.write(json.dumps(row, ensure_ascii=False) + "\n"); fh.flush()
            if i % 25 == 0 or row["status"] == "error":
                print(f"[{i}/{len(todo)}] {row['status']} {Path(row['path']).name} pages={row.get('pages')} w/p={round(row.get('words_per_page',0),1)} ph={row.get('placeholder_like_slides')}", flush=True)
    print("extraction pass complete", flush=True)


if __name__ == "__main__":
    main()
