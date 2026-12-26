"""Review quantitative extrema against editable PowerPoint tables.

Usage: python academic_check.py deck.pptx
Print JSON. Status 1 means a possible inconsistency, 2 means the input failed.
No matches is reported explicitly. This is a narrow check for simple tables.
"""
import argparse
import json
import re
from decimal import Decimal

from pptx import Presentation
from pptx.enum.shapes import MSO_SHAPE_TYPE


def flatten(shapes):
    for shape in shapes:
        if shape.shape_type == MSO_SHAPE_TYPE.GROUP:
            yield from flatten(shape.shapes)
        else:
            yield shape


def compact(value):
    return re.sub(r"\s+", "", value).replace("−", "-")


def numeric(value):
    # When reported as mean ± spread, compare only the central estimate.
    match = re.fullmatch(r"([-+]?\d+(?:\.\d+)?)(?:±\d+(?:\.\d+)?)?%?", value)
    return Decimal(match[1]) if match else None


def check(path):
    deck = Presentation(path)
    tables = []
    texts = []
    for page, slide in enumerate(deck.slides, 1):
        for shape in flatten(slide.shapes):
            if shape.has_table:
                tables.append((page, [[compact(cell.text) for cell in row.cells]
                                      for row in shape.table.rows]))
            elif shape.has_text_frame:
                texts.extend((page, compact(p.text)) for p in shape.text_frame.paragraphs)

    checks = []
    extrema = []
    for page, rows in tables:
        if len(rows) < 3:
            continue
        columns = []
        for header, *values in zip(*rows):
            parts = re.fullmatch(r"(.+?)[（(]([^()（）]+)[）)]", header)
            label, unit = parts.groups() if parts else (header, "")
            numbers = [numeric(value) for value in values]
            if label and None not in numbers:
                columns.append((label, unit, numbers))
        for metric, unit, values in columns:
            for word, operation in (("最低", min), ("最高", max)):
                best = operation(values)
                winners = [i for i, value in enumerate(values) if value == best]
                extrema.append(dict(page=page, metric=metric, unit=unit, kind=word,
                                    value=str(best), rows=[i + 2 for i in winners]))
                for condition, key_unit, keys in columns:
                    if condition == metric or not key_unit or len(set(keys)) != len(keys):
                        continue
                    pattern = re.compile(re.escape(condition) + r"(?:为|=)?([-+]?\d+(?:\.\d+)?)"
                                         + re.escape(key_unit) + r"时[，,]?" + re.escape(metric) + word)
                    for claim_page, text in texts:
                        for match in pattern.finditer(text):
                            claimed = Decimal(match[1])
                            checks.append(dict(claim_page=claim_page, table_page=page,
                                               text=match[0], expected=[str(keys[i]) for i in winners],
                                               unit=key_unit, match=claimed in [keys[i] for i in winners]))
    conflicts = sum(not item["match"] for item in checks)
    return dict(tables=len(tables), extrema=extrema, checks=checks, conflicts=conflicts,
                status="review" if conflicts else ("matched" if checks else "no_matching_claims"))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pptx")
    args = parser.parse_args()
    try:
        result = check(args.pptx)
    except Exception as error:
        parser.error(str(error))
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return int(bool(result["conflicts"]))


if __name__ == "__main__":
    raise SystemExit(main())
