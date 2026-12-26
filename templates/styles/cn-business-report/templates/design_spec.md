---
style_id: cn-business-report
kind: style
summary: Chinese workplace reporting method that leads with scope and quantified results, keeps shortfalls visible, and closes on a dated next-stage plan.
keywords: [述职报告, 工作总结, 年终汇报, 毕业答辩, 中文商务]
---

# Chinese Business Report — Style Specification

> Method and design defaults only. No project communication contract, brand identity, page structure, or SVG prototypes.

## I. Style Overview

| Property | Value |
|---|---|
| Style Name | Chinese Business Report |
| Best Fit | 述职报告、工作总结、年终汇报、季度复盘,以及同源的毕业答辩、开题报告、公司介绍、活动策划——凡是中文语境下向评审者交代「做了什么、达成多少、还差什么、下一步怎么办」的场合 |
| Reusable Intent | Let a reviewer who did not watch the work happen verify it in minutes: what the scope was, what was delivered with what measure, where it fell short, and what happens next. The deck is judged on whether the accounting is complete and checkable, not on how impressive it sounds |
| Sources | Distilled 2026-10-23 from structural analysis of 327 Chinese business templates (OOXML theme, layout, and text-run statistics; no page was rendered). Font ladder, page roles, and colour families are aggregated observations of that corpus, not an official standard. Treat every value as a tendency, not a spec |

## II. Communication Method

- **Preferred Mode**: custom
- **Mode References**: briefing, pyramid
- **Mode Behavior**: Chinese reporting audiences expect to learn the scope before they hear any conclusion, and expect each conclusion to arrive in front of its evidence. Open briefing-style — period, remit, target — then run each item pyramid-first: state the result or the number, then support it. Reversing either layer breaks the reading: a conclusion without scope reads as boasting, and process shown before its result reads as padding. When time is cut, drop items, never drop the scope frame or the shortfall page.
- **Argument Flow**: 工作概述 (period, remit, target) → 主要工作与量化成果, grouped by item rather than chronologically → 亮点或典型案例, at most one → 存在的不足, stated plainly → 下阶段计划, with dates and owners → 收束表态. The order is fixed because the reviewer is ticking boxes in this sequence; moving the shortfall page to the end or folding it into the plan reads as concealment.
- **Page Message Discipline**: One item or one conclusion per page, titled with the item or the finding — never with "第一部分" or "工作回顾". Every quantity that matters appears on the page as a number, not only in the narration, and carries its base and interval. A page whose takeaway lives only in the speech is not finished.
- **Claim Discipline**: Keep 完成 / 达成 / 提升 distinct from 参与 / 协助 / 推进, and never let one drift into the other across pages. Every percentage names its base — 同比 or 环比, which period, what population. Report unfinished work as a measured gap rather than 基本完成 or 稳步推进. Never invent a figure to fill a layout slot; a page with an honest blank is acceptable, a fabricated number is not.

## III. Page Role Vocabulary

| Role | Communication Job | Evidence Obligation | Composition Tendency |
|---|---|---|---|
| Cover 封面 | Declare the reporting period, the reporter, and the occasion | Period and reporter name must be real and current, not a 20XX placeholder left from a template | Full-bleed business photograph under a dark scrim, or a wide white field with one oversized numeral; title set far larger than everything else |
| Contents 目录 | Tell the reviewer how many parts and in what order | Item count must match the sections actually delivered | Four to six numbered entries, one accent numeral each, no decorative icons |
| Section divider 章节页 | Mark the switch between parts | The part number and its name must agree with the contents page | One very large numeral (01–04) on an empty or single-photo field; near-zero text |
| Scope 工作概述 | Establish the period, remit, and target the rest is measured against | Name the window, the responsibility area, and the target if one was set | Left-aligned paragraph block with a thin timeline or a three-column remit strip |
| Result panel 成果数据 | Deliver the quantified outcome | Each figure carries unit, base, and interval; the comparison is visible, not implied | Two to four oversized numerals with small captions; one supporting chart at most |
| Work item 分项工作 | Report one line of work and what it produced | State the action and its measurable output, not the effort spent | Image-left / text-right, or a three- or four-column card row sharing one baseline |
| Process and timeline 流程时序 | Show stages, gates, or a schedule | Dates and stage names must be real; no generic arrow chain | Horizontal stages with a connecting rule; vertical for more than six stages |
| Comparison 对比 | Show this period against a baseline | Both sides measured on the same basis, same scale, same definition | Paired columns or a two-series chart; the decisive difference annotated, not left to the reader |
| Highlight case 典型案例 | Carry one concrete story behind the numbers | Tie the case to a figure already reported, and say what it demonstrates | Photo-led page with a short caption; resist turning it into a second results page |
| Shortfall 不足与问题 | Report what did not land | Name the gap with its measure and the reason; no softening adverbs | Deliberately quiet: neutral ground, no accent fill, no celebratory imagery |
| Next plan 下阶段计划 | Commit to dated actions | Each action carries a date or milestone and an owner | Table or timeline with three to five rows; dates in a consistent column |
| Closing 结尾 | Return the floor to the reviewer | Restate one commitment, not a summary of the whole deck | One line plus a plain 谢谢; reuse the cover's ground for closure |

## IV. Evidence & Data Expression

- **Argument Trace**: Every headline figure resolves to a stated period, population, and collection method, and every qualitative claim resolves to the item that produced it. Where the work cannot be measured, say what stands in for the measure rather than substituting an adjective.
- **Charts**: Use the four forms this audience reads without instruction — column for period-on-period change, line for trend, ring or bar for composition, gauge for completion rate. Label the baseline explicitly (去年同期 / 上季度 / 目标值), keep one scale across compared panels, and annotate the single comparison the claim rests on. Never use 3D, bevel, or shadow effects; never truncate an axis; never show a completion gauge without its denominator.
- **Tables**: Use tables for task lists, indicator sheets, and the next-stage plan. Keep a bold header row, one indicator per row, units in the header not in every cell, and a visible column for dates or owners in any plan table. Mark which figures are self-reported and which come from a system of record.
- **Sources**: Cite on the page where a figure first appears, in a form the reviewer can check (system name, report title, or statistics window). When a figure is an estimate, label it as one in the same line, not in a footnote.
- **Native Editability**: Prefer native, editable charts and tables — a reporting deck is normally revised after review, and a pasted image cannot absorb a corrected number. Keep the underlying numbers on the page or in speaker notes so a revision does not require re-measuring.

## V. Visual System Defaults

- **Preferred Visual Style**: custom
- **Visual Style Behavior**: Two implementations both belong to this style and should be chosen by occasion, not mixed. Photo-led — full-bleed business photography under a dark scrim with oversized type on top — suits year-end and outward-facing reporting where credibility is carried by the imagery. Geometric-minimal — hairline rings, thin rules, high white ratio, and small accent fills on a near-white ground — suits defence, proposal, and internal review where the content must stay legible and unemotional. Neither uses illustration, mascots, or decorative clutter.
- **Visual Style References**: photo-editorial, soft-rounded
- **Composition**: Build on a 12-column grid with generous outer margins. Cover takes either a full-bleed image or a wide white field; content pages use image-left / text-right or a three-to-four column card row on one baseline; section dividers hold a single oversized numeral. Keep the title anchor in the same place across content pages so the reviewer learns where to look.
- **Density**: This audience tolerates more text than a Western keynote and expects 3–5 points per page at 12–16pt body size. Beyond five parallel points, split the page rather than shrinking type. Let the scope, shortfall, and closing pages breathe; allow the plan table and indicator pages to tighten under one grid while staying legible at rendered size.
- **Decoration**: Restrict decoration to hairline rules, flat colour blocks, thin rings, and oversized numerals. Ban gradient spheres, glassmorphism, drop shadows on cards, 3D icon sets, and any ornament repeated on every page purely to fill space.
- **Color Behavior**: One primary hue carries 60–70% of the accent area, one supporting hue carries contrast in charts, and everything else stays neutral grey. Across the analysed corpus the most common foreground dark is a desaturated slate around `#414455` (a third of decks), red families split into an official `#C00000` and a softer coral `#E24848`, and blue families into a technical `#0070C0` and a deep `#002060`. Choose by occasion — red for ceremonial and year-end, blue for technical and proposal, slate for neutral corporate — and let a confirmed Brand identity override all of these.
- **Typography Character**: Set Chinese in 思源黑体, 微软雅黑, or 苹方, and use a lighter weight of the same family for display titles to open the hierarchy; set Latin and numerals in Arial for alignment with Chinese glyph widths. The measured ladder across the corpus clusters at 12 / 14 / 16 / 18 / 20 / 24pt, with titles reaching 32–48pt and covers 60–96pt; keep adjacent levels at least 1.3× apart so the hierarchy survives projection. Exact families remain a current-project or Brand decision.

## VI. Image & Icon Direction

- **Image Usage**: Business photography — meeting rooms, teams at work, handshakes, offices — carries credibility on covers and section dividers and is close to mandatory in outward-facing decks. Data pages need no image. Prefer a real photograph of the actual team or site over stock when one exists; a stock photo of unrelated people is worse than a clean typographic page.
- **Image Treatment**: Full-bleed images take a 40–60% dark scrim so white type stays legible; card images take a modest corner radius and consistent crop ratio; keep one treatment per deck. Do not apply heavy filters, duotones, or decorative frames, and never place body text on a busy area without a scrim.
- **Icon Treatment**: Use one line-icon family at 1.5–2px stroke, monochrome in the primary hue or 60% grey, sized consistently across the deck. Icons mark a category or a step, never a quantity. Ban multicolour 3D icons, emoji, and clip-art.

## VII. Review Focus
<!-- visual-review-trigger: explicit-user-only -->
> Apply this section only after the user explicitly activates visual review. It never triggers that stage.

- Every reported figure on a results page carries its base, interval, and unit in the same visual block.
- The shortfall page exists, is not visually softened, and names a measured gap rather than an adverb.
- Cover, section, and content pages differ by at least 1.3× in type size at every step of the ladder.
- No 20XX, LOGO, or 汇报人 placeholder survives into the delivered file.
