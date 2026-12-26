---
brand_id: cn-navy-gold
kind: brand
summary: Restrained slate-and-bronze corporate palette for Chinese business reporting, where a desaturated navy ground carries authority and bronze marks the few numbers that matter.
primary_color: "#414455"
---

# CN Navy Gold — Brand Specification

> Identity-only preset. No SVG page roster — pages are composed freely under these constraints.

## I. Brand Overview

| Property | Value |
|---|---|
| Brand Name | CN Navy Gold |
| Use Cases | 年终总结、述职报告、公司介绍、对外商务汇报 — occasions that must read as established and calm rather than promotional |
| Tone | Composed, corporate, slightly formal; capable without boasting |
| Sources | Derived 2026-10-23 from a 327-deck Chinese business template corpus: the slate ground is the single most common foreground dark in that set (107 of 327 decks cluster around it), and the bronze accent appears in 26. Values below are corpus-derived approximations, not any company's official specification |

## II. Color Scheme

| Role | HEX | Provenance | Notes |
|---|---|---|---|
| primary | `#414455` | approx | Desaturated navy-slate; the workhorse dark for titles, headers, and full-bleed scrims. Corpus-derived, not an official value |
| accent | `#B88954` | approx | Bronze; reserved for the one number or rule that must be seen first |
| accent-light | `#DDB776` | approx | Pale bronze for chart fills and hover states, never for text on white |
| bg | `#FFFFFF` | approx | Default light presentation ground |
| surface | `#F2F2F0` | approx | Card and panel ground, one step off white |
| border | `#DCDCE0` | approx | Hairline rules, table borders, and dividers |
| muted-text | `#6B6F78` | approx | Captions, sources, and secondary labels |

Spend the bronze thinly. It carries the deck's only warm note, so it works as a controlled highlight on an otherwise cool page and fails the moment it becomes a field colour behind paragraphs. Keep large areas in slate and white, put bronze on a single figure, a single rule, or a single active state per page, and never let bronze and a second saturated hue compete on the same page. The slate is dark enough to hold white type at 16pt and above; below that size, use it as text on white instead of as a fill.

## III. Typography

| Role | Family | Weight |
|---|---|---|
| display | `"Source Han Sans SC", "Microsoft YaHei", sans-serif` | 300–400 |
| title | `"Source Han Sans SC", "Microsoft YaHei", sans-serif` | 600–700 |
| body | `"Source Han Sans SC", "Microsoft YaHei", sans-serif` | 400 |
| numeral | `Arial, "Helvetica Neue", sans-serif` | 700 |

> Display titles take the lighter weight to open the hierarchy against bold body labels — the contrast is what makes a Chinese page read as designed rather than merely large. No font is bundled; keep to faces installed on the presenting machine and never rely on PowerPoint to substitute silently.

## IV. Logo

- File: `none`
- Usage: never

No mark is bundled, and none may be redrawn or approximated. Where a reporting entity must appear, set its name as editable text in the title face. Install an officially supplied asset into this workspace's `images/` directory if one exists, and record its clear-space rule here at that time. Never imply affiliation with any organisation whose colours happen to resemble this palette.

## V. Voice & Tone

- Formality: formal
- Person: 我们 / 本部门 in reporting voice; 您 when addressing the reviewer
- Emoji: forbidden
- Abbreviations: spell out on first use, then abbreviate consistently

> Reporting convention rather than a brand token. State results before the effort that produced them, attach every figure to its period and base, and keep shortfalls in plain language without softening adverbs.

## VI. Icon Style

- Preference: stroke
- Stroke: 1.5–2px, one family across the deck
- Colour: primary at full strength, or muted-text grey; never bronze except for a genuinely active state

> Presentation convention, not a brand token. Icons mark a category or a step and never stand in for a quantity; a numeral set large is always stronger than an icon set large.
