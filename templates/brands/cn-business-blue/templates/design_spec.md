---
brand_id: cn-business-blue
kind: brand
summary: Technical blue palette for Chinese project proposals, defence sessions, and data-heavy reporting, built on a mid-blue that reads as precise and a deep navy that holds structure.
primary_color: "#0070C0"
---

# CN Business Blue — Brand Specification

> Identity-only preset. No SVG page roster — pages are composed freely under these constraints.

## I. Brand Overview

| Property | Value |
|---|---|
| Brand Name | CN Business Blue |
| Use Cases | 开题报告、毕业答辩、技术方案、项目复盘、数据分析汇报 — occasions judged on rigour rather than ceremony |
| Tone | Technical, precise, unemotional; credible rather than enthusiastic |
| Sources | Derived 2026-10-23 from a 327-deck Chinese business template corpus, where the technical blue family appears in 58 decks and the deep navy in 30. Blue is the single largest hue family in that corpus (99 of 327 decks lead with some blue). Values are corpus-derived approximations, not any organisation's official specification |

## II. Color Scheme

| Role | HEX | Provenance | Notes |
|---|---|---|---|
| primary | `#0070C0` | approx | Technical mid-blue; chart series, section rules, and active states |
| accent | `#00B0F0` | approx | Bright cyan-blue for secondary series and callouts; never for body text |
| deep | `#002060` | approx | Deep navy for titles, dense table headers, and photo scrims |
| bg | `#FFFFFF` | approx | Default light ground |
| surface | `#F1F6FB` | approx | Cool card ground, one step off white |
| border | `#D5E3EE` | approx | Hairline rules, table borders, and chart gridlines |
| muted-text | `#5F6B76` | approx | Captions, units, and annotations, cool grey |

The two blues must not compete: the mid-blue carries data and interaction, the navy carries structure and type. Keep the bright cyan to a single series or a single callout per page — used broadly it reads as a consumer-tech gradient. In charts, order series navy → mid-blue → cyan → grey so the visual weight follows the narrative weight, and keep gridlines in the border tone so the data stays the darkest thing on the page. This palette is chosen for legibility under scrutiny, so never trade contrast for atmosphere.

## III. Typography

| Role | Family | Weight |
|---|---|---|
| display | `"Source Han Sans SC", "Microsoft YaHei", sans-serif` | 300–400 |
| title | `"Source Han Sans SC", "Microsoft YaHei", sans-serif` | 600–700 |
| body | `"Source Han Sans SC", "Microsoft YaHei", sans-serif` | 400 |
| code | `Consolas, "Cascadia Mono", monospace` | 400 |
| numeral | `Arial, "Helvetica Neue", sans-serif` | 700 |

> Numerals in Arial align with Chinese glyph widths better than most substituting faces, which matters on any page with a column of figures. Code and parameter names take the monospace face at the same size as body text — never shrink them to fit. No font is bundled; verify availability on the presenting machine, since a silent substitution can reflow a dense table.

## IV. Logo

- File: `none`
- Usage: never

No mark is bundled, and institutional marks may not be approximated. Set the entity's name as editable text in the title face. Install an official asset into this workspace's `images/` directory if the occasion requires one, and record its clear-space rule here at that time. A defence deck with no mark is entirely normal; a defence deck with a wrong mark is a credibility problem.

## V. Voice & Tone

- Formality: formal
- Person: 我们 / 本研究; address the committee as 各位老师
- Emoji: forbidden
- Abbreviations: define at first occurrence, then use consistently; repeat the definition in the appendix

> Technical register: state the method before the result, the result before the interpretation, and the limitation before the conclusion. Define every symbol and unit the first time it appears, and keep one notation per quantity across the whole deck — inconsistent notation is the fastest way to lose a technical audience.

## VI. Icon Style

- Preference: stroke
- Stroke: 1.5px, one family across the deck
- Colour: primary or muted-text grey; no filled or two-tone icons

> Presentation convention, not a brand token. On technical pages an icon usually costs space and adds nothing — prefer a labelled axis, a numbered step, or a schematic. Where an icon is genuinely needed, it marks a process step or a category and never a measured quantity.
