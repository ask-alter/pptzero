"""Compare a talk or defense against the corresponding empirical presentation sample."""
import argparse
import csv
import json
from pathlib import Path
from statistics import quantiles

from academic_metrics import measure


def features(row):
    pages = int(row["pages"])
    return (float(row["aspect"]), int(row["multi_picture"]) / pages, int(row["tokens"]) / pages)


def profile(path, genre):
    file = Path(__file__).resolve().parents[1] / "references" / "academic-supplement.csv"
    with file.open(encoding="utf-8-sig") as stream:
        data = [row for row in csv.DictReader(stream)
                if row["decision"] == "included" and row["group"] == genre]
    metrics, _ = measure(path)
    # An empty language ratio marks a source with unusable text encoding.
    data = [row for row in data if row["han_share"] and row["sha256"] != metrics["sha256"]]
    same = [row for row in data if row["ext"] == path.suffix[1:].lower()]
    if len(same) >= 8:
        data = same
    language = [row for row in data if (float(row["han_share"]) >= .5) == (metrics["han_share"] >= .5)]
    if len(language) >= 8:
        data = language

    scales = []
    ranges = {}
    for key, values in zip(("aspect", "multi_picture_fraction", "text_units_per_page"),
                           zip(*(features(row) for row in data))):
        low, mid, high = quantiles(values, n=4, method="inclusive")
        ranges[key] = [round(v, 3) for v in (low, mid, high)]
        scales.append(max(high - low, .1 if key == "aspect" else .01))
    observed = features(metrics)

    def distance(row):
        return sum(abs(a - b) / scale for a, b, scale in zip(observed, features(row), scales))

    nearest = sorted(data, key=distance)[:3]
    return dict(genre=genre, sample_size=len(data), formats=sorted(set(r["ext"] for r in data)),
                pages=metrics["pages"], observed=dict(zip(ranges, observed)),
                quartiles=ranges, references=[dict(id=r["id"], url=r["url"]) for r in nearest])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("genre", choices=["conference", "defense"])
    parser.add_argument("path", type=Path)
    args = parser.parse_args()
    if not args.path.is_file():
        parser.error(f"input file not found: {args.path}")
    if args.path.suffix.lower() not in {".pdf", ".pptx"}:
        parser.error("supply a PPTX or PDF file")
    try:
        result = profile(args.path, args.genre)
    except Exception as error:
        parser.error(f"could not measure {args.path}: {error}")
    print(json.dumps(result, ensure_ascii=False, indent=2))
