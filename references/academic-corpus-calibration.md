---
description: Audited academic presentation corpus (v4, 2026-12-25) with measured anchors, inclusion rules, overlays, native object counts and known limits.
---

# Academic Corpus Calibration — v4 (2026-12-25)

This file is the historical v4 quantitative reference for the skill's academic
corpus. Earlier “112/155/267” and v3 “100-deck” headline numbers are superseded
for design calibration (v3's audited 100 files were included in our candidate
pool and re-measured by the same extractor and pipeline). Use numbers below as
**observed descriptive anchors, never genre quotas or causal claims**.

## 1. What was evaluated and retained

We evaluated **1047 unique candidate files** (SHA-256 unique paths; input
feature file SHA-256 `0846afdabe256451…`) collected from public sources and a locally
re-verified prior pool, then applied structural gates, placeholder and
course/genre rules, human review of NSFC and sampled records, SHA-256 +
export-pair + body-shingle near-deduplication, and source independence caps.

| Retention tier | Count | Definition |
|---|---:|---|
| **`core`（三大目标正式口径）** | **410** | Verified target-genre decks used for core statistics below; `accepted=True` in the CSV |
| **`auxiliary`（单列参考桶，不进核心统计）** | **112** | 72 other-degree (master's/diploma) defenses, 31 conference tutorials/workshops, 5 PhD proposal/pre-defense/progress decks, 2 international grant pitch decks, 1 group-meeting seminar, 1 official NSFC system manual |
| **`excluded`（排除）** | **525** | Each has an explicit `exclude_reason` in the catalog |
| **合计** | **1047** | Every evaluated file appears once with a unique `id` and SHA-256 |

### Core groups (n = 410)

| Group | n | Distinct sources* | Native PPTX / PDF | Languages (zh / en / non-en Latin / mixed) | Pages median [min–max] (IQR) | Word units/page (median of deck means) | Pages with a large image (median share) | 16:9 page share |
|---|---:|---:|---:|---|---|---:|---:|---:|
| Conference research talks / invited reports | **333** | 296 | 90 / 243 | 2 / 319 / 12 / 0 | **28 [8–164]** ([20.0, 42.0]) | 42.62 | 50% | **83.8%** |
| PhD / doctoral final defense | **59** | 53 | 7 / 52 | 2 / 54 / 3 / 0 | **68 [21–352]** ([42.0, 104.0]) | 60.64 | 51% | **48.8%** |
| NSFC experience / method lectures | **8** | 8 | 1 / 7 | 中文 8 | 18.0 [11–55] ([11.2, 35.0]) | 80.71 | 100% | 37.3% |
| NSFC policy / form-filling training | **10** | 10 | 2 / 8 | 中文 10 | 40.0 [30–122] ([32.5, 75.2]) | 141.2 | 100% | 41.2% |

\* A “source” is a distinct GitHub repository, OSF node GUID, USENIX slide URL, or
university page URL. Additional independence caps per group: **at most 2 decks per
GitHub repo, 3 per GitHub owner, 2 per OSF node, 20 per USENIX conference-year**.
We had more eligible USENIX slides available but deliberately capped overflow
(86 items excluded by that cap alone) so one venue could not dominate.

**What is deliberately NOT in core stats**: live NSFC panel-review defense decks
(**0 verified public originals**; commercial template sites like 1ppt/稻壳 are
excluded as templates, never counted as real NSFC defenses); master's or unknown
degree defenses; PhD proposal/开题/预答辩 (5 auxiliary files, incl. one Chinese
materials-science 预答辩 `0493-2`); and official system manuals.

## 2. Measured definitions and overlay analysis (why page counts mislead)

Units: pages are physical PDF pages or PPTX slides. “Word units” = 1 per Han
character + 1 per Latin alphanumeric token (not equal to English words).
“Large image” = raster image covering at least 0.8% of page area (vector plots
and small icons are under-counted). Title length is median characters of
auto-extracted top-line titles (heuristic: running headers occasionally mislabel).

**Adjacent-page text-overlap overlay proxy** (computed on retained PDFs):
an adjacent pair with >=8 tokens in both pages and text containment
`min_shared/|smaller| >= 0.85` is treated as a step-reveal state of the same slide;
image-only/sparse pairs count as separate content pages and do not enter the
overlay-ratio denominator. “Estimated non-overlay pages” is therefore a **text-based
approximation**, not a hand-counted spoken slide total.

| Group (PDF subset) | PDF n | Physical pages median | Estimated non-overlay pages median | Inflation ratio median (P90) | Decks with >=30% step-reveal adjacent pairs |
|---|---:|---:|---:|---:|---:|
| Conference research | 243 | 31 | 23 | 1.12 (P90 2.26) | 87 / 243 |
| PhD final defense | 52 | 69.5 | 49.0 | 1.21 (P90 2.14) | 22 / 52 |

Extreme examples: `zpoline` (USENIX ATC 2023, `usenix-atc23-0091`) has **125 physical
PDF pages** but an estimated **13 non-overlay content frames** (inflation ~9.6×);
`Karma` (USENIX OSDI 2023, `usenix-osdi23-0225`) has **164 physical pages** and an
estimated **22 non-overlay frames** (~7.5×). USENIX 12–15 minute conference talks
often distribute Beamer step-reveals as separate PDF pages.

## 3. Native PowerPoint objects in real decks (100 core PPTX files)

Core retained files include **100 native PPTX** (24.4% of core;
v3 had 14/100) and 127 PPTX across all retained files.

| Native object presence in core PPTX | All core PPTX (n=100) | Conference core PPTX (n=90) | PhD defense core PPTX (n=7) |
|---|---:|---:|---:|
| Contains native PowerPoint chart object (`<c:chart>`) | 8.0% (8/100) | 8.9% (8/90) | 0.0% (0/7) |
| Contains native PowerPoint table (`<a:tbl>`) | 34.0% (34/100) | 34.4% (31/90) | 28.6% (2/7) |
| Has OMML math (`m:oMath`) on >=1 slide | 6.0% (6/100) | 4.4% (4/90) | 28.6% (2/7) |

Caveat: PDF vector equations are not counted as OMML, and small PPTX samples limit
generalization. Still, this helps reconcile an apparent tension: most real
presenters paste analysis-figure images or draw vector graphics rather than native
charts, while a few strong math talks use native editable math. Recommended
synthesis: **keep pipeline figures (micrographs, spectra, model plots) at original
fidelity as images; author equations with native OMML markers and use native
charts/tables when carrying editable data** (`academic-patterns.md` §4).

## 4. Typography, aspect ratio and rights observations

- **Fonts**: conference top fonts by extracted span count are Arial/Calibri and
  LaTeX Beamer sans (CM Sans / Latin Modern Sans); doctoral defenses are heavily
  Beamer-dominated (`cmss8`/`cmss10` top font spans), consistent with their **48.8%
  16:9** share (4:3/16:10 remain common in doctoral defenses, versus **83.8% 16:9**
  in conferences). Chinese NSFC talks use Microsoft YaHei/SimHei and older CJK
  fonts (some legacy PDF font names extract with encoding mojibake — do not copy
  garbled PDF font names into authored decks).
- **Titles**: median of per-deck median title lengths is 26 characters for
  conference talks and 25.5 for doctoral defenses — short labels are common;
  claim-sentence titles remain a recommended method, not an observed norm.
- **Licences**: only **33 / 410** core files carry a
  verified explicit open licence (repo/API `MIT`, `Apache`, `CC-BY` etc.); the
  remaining **377** are publicly accessible with no explicit open
  licence or no licence metadata. Public availability is NOT permission to
  redistribute. Raw third-party PPT/PDF files are therefore **not shipped** in this
  package; we ship `source_url`, SHA-256, licence tier, derived measurements and
  short attributed evidence notes (`scripts/corpus-tools/` scripts enable recomputation).

## 5. Reproducibility and limits

Bundled inside pptzero: `references/academic-corpus-catalog.csv` (all 1047
evaluated rows with `retention_tier`, `group`, `exclude_reason`, `sha256`,
`source_url` and metrics) and `references/academic-corpus-stats.json` (all
aggregates and methodology). The release package root also carries `scripts/corpus-tools/`
(`extract_features.py`, `select_and_analyze.py`, `compute_overlay.py`) with the
exact rules and embedded manual-review overrides used to produce these numbers.

Limits: convenience sample skewed to CS/systems conferences (USENIX cap applied)
and English STEM; Chinese conference research orals (2) and Chinese PhD final
defenses (2) are small, so their medians are reported but **not** treated as
representative Chinese genre norms; no NSFC live panel-review originals; no
causal evidence that a visual style improves funding/defense outcomes; no
unvalidated “claim-title ratio” statistic.
