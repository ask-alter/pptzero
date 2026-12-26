---
description: Evidence-bounded patterns for conference talks, funding proposals, and doctoral defenses.
---

# Academic Presentation Patterns (v4)

Use these patterns when the request names a conference talk, grant/funding
application or mock review, thesis/dissertation proposal, or PhD/doctoral
defense. They refine the selected pptzero route; they do not replace it.
They are **design defaults**, not sponsor rules or empirical laws. Quantitative
numbers live in `academic-corpus-calibration.md` and `academic-corpus-stats.json`
(single source of truth; this file intentionally does not duplicate counts that
could drift).

## 1. Genre jobs and practical rosters

| Genre | Job the deck must do | Useful starting flow (adapt to facts/time) |
|---|---|---|
| Conference talk | Let a specialist audience understand one contribution and its evidence | Problem → gap → contribution → method → decisive comparison → limitation → conclusion |
| Funding application support | Help the applicant/reviewers see a worthwhile, feasible question; for formal submission follow the sponsor's live form | Need → gap → central question/hypothesis → aims → approach/feasibility → outcomes; add budget only when the current rules require it |
| PhD opening / proposal defense | Show the question is open, the plan is credible and the student owns it | Background → gap → questions → proposed work → preliminary evidence → risks/timeline (kept distinct from final defense stats in our corpus) |
| PhD final defense | Demonstrate an original, bounded contribution supported by completed work | Motivation → questions/contributions → methods → evidence chapters → limitations/future work → publications/thanks |

Plan by speaking time and argument, never by a fixed page quota. PDF overlays
(Beamer step-by-step reveal), handouts and backup pages inflate physical page
counts: in our corpus, adjacent-page text overlap in many Beamer PDFs reflects
animation states rather than new content.

## 2. Evidence hierarchy and page jobs

For substantive result pages, prefer: **Claim → Evidence (figure/table/derivation)
→ Interpretation → Source**. Not every page needs all four: equation derivations,
notation maps and method schematics are primary content in technical talks, so do
not pad formula slides with prose.

## 3. Page titles

Recommended default for substantive results: a **claim-bearing title** the reader
can test against the figure (e.g., "Two-stage assay separates binding from
transport" rather than bare "Methods"). This is a deliberate design method, not a
claim that most real decks use it. For formula/notation-heavy pages, topic labels
are fine if a one-line takeaway or speaker note supplies the reading. Topic labels
are appropriate for dividers, agendas, backup and references.

## 4. Native editable math, charts and tables (verified workflow)

Academic decks benefit from editable Office objects, and this skill compiles them:

1. **LaTeX → editable Office Math (always active on export)**: use
   `data-pptx-replace-with="formula"` block groups with one `<metadata
   type="application/json">` child (`latex`, `display: "block"`, `font_size`,
   `color`, `align`) and matching `data-pptx-x/y/width/height/bounds`, or inline
   `<tspan data-pptx-inline-formula="...">preview</tspan>`. Follow
   `references/native-formula.md`. Output is standard `m:oMath` (Cambria Math);
   WPS/Keynote/LibreOffice rendering is outside the Office Math contract.
2. **Native PowerPoint charts and tables (`--native-charts-and-tables`)**: author
   SVG-first markers `data-pptx-replace-with="chart|table"` with complete JSON
   metadata (`ppt-master.semantic-table.v2` for tables) AND visible SVG fallback,
   and put `data-pptx-bounds="x y w h"` on the root `<g>` (the Quick final checker
   requires `data-pptx-bounds` on root groups; omitting it fails the gate).
   Run in this verified order:
   - `python ${SKILL_DIR}/scripts/compact_svg_styles.py <project>/svg_output --inplace`
   - `python ${SKILL_DIR}/scripts/stamp_native_fallbacks.py <project>/svg_output --write`
   - `python ${SKILL_DIR}/scripts/svg_quality_checker.py <project> --quick-generate --canonical-authoring --stage final --json`
   - `python ${SKILL_DIR}/scripts/svg_to_pptx.py <project> --quick-generate --native-charts-and-tables`
   Parity findings between SVG fallback and JSON block `--native-charts-and-tables`
   until reconciled; default `svg_to_pptx` without that flag still exports the SVG
   fallback shapes cleanly. Pipeline-produced figures (micrographs, SEM/TEM, XRD
   patterns, simulation renders) should be imported at original fidelity rather
   than redrawn — see `templates/styles/academic-research/templates/design_spec.md`.
3. **Verify the final PPTX in Office when possible**: after export, run
   `python ${SKILL_DIR}/scripts/export_pptx_png.py <file.pptx> <preview_dir> --only 1,3-5`
   to render real PowerPoint slides (`--dpi` honored, aspect ratio preserved,
   `--backend pdf` uses LibreOffice+PyMuPDF where PowerPoint is absent). This
   catches native-object rendering issues that Playwright SVG previews cannot see.

## 5. Genre-specific moves

### Conference talk

- Open with the concrete problem and the specific gap in current answers; show the
  contribution early and pay for it with method and evidence.
- One comparison per result page; align baselines/conditions, show uncertainty
  (error bars / intervals with stated meaning), label log axes, and name limitations.
- Aspect ratio: in our v4 corpus most research conference slides are 16:9, but a
  substantial Beamer minority remains 4:3/16:10 — follow the venue or user brief.
- A repeated roadmap ("question → result" return) helps orientation; keep the
  repeated frame identical except for the current highlight. Distinguish real
  conference orals (often 15–30 content slides for 12–20 min) from 60+ page
  keynotes/tutorials and step-reveal overlay PDFs.
- Prefer `templates/styles/academic-research` Style defaults: color encodes a
  declared group/condition consistently across every figure, with non-color cues
  (marker shape, line style, direct label) for grayscale/color-vision safety.

### Funding application and mock review (NSFC)

- Separate **formal application writing** from a **presentation/rehearsal**.
  Official annual notices and the live system form control formal submissions.
- **Always check the current application year** on `nsfc.gov.cn` before stating
  rules (the annual notice is typically published around mid-January; as of
  2026-12-25 the 2027 annual concentrated-application notice had not yet been
  published, and several 2027 international cooperation guides were already live).
- Verified 2026 baseline rules (re-verify for 2027+):
  - Youth science fund **A, B and C** categories (and pilot youth-student basic
    research projects) use lump-sum funding (包干制): **no application-stage budget
    is prepared**. Other types (General/面上, Key, etc.) use budget-based management
    (预算制) unless the current year's notice says otherwise. Never invent budget
    tables for lump-sum categories.
  - 2026 "申请书瘦身提质" reform: **General Program (面上) and Youth C** body text is
    organized in three parts — 立项依据、研究内容、研究基础 — without preset rigid
    sub-headings for 研究内容, with body length in principle **no more than 30 pages**
    and concise expression encouraged. Do not force applicants back into an
    eight-part formulaic outline; for mock-review slides mirror the applicant's
    actual current-system form rather than an invented official slide template.
  - Applicants must write the application **in person** (申请书应当由申请人本人撰写).
    **Do not use directly AI-generated applications, progress reports or final
    reports, and do not use unverified generated content.** When generative AI is
    used to track research trends or organize references, the applicant must
    verify truthfulness/accuracy manually, take responsibility, **truthfully
    declare usage and label generated content** per national rules
    (《人工智能生成合成内容标识办法》 etc.).
  - Research attribute selection ("自由探索类基础研究" vs "目标导向类基础研究")
    for pilot classified review (General, Youth C, Key) and truthful author-order /
    personal-contribution labeling on representative publications are required
    by the 2026 notice.
- This skill supports **organizing user-verified facts, logic maps, rehearsal
  slides and mock-review checklists** — it is not an official grant-writing bot
  for ready-to-submit applications. Never fabricate data, preliminary results,
  budgets, CV metrics or citations.
- Public NSFC **experience/method lectures** repeatedly emphasize: why this
  scientific question (not slogans), what will be done, how and why the applicant
  can do it, with preliminary data clearly labeled as completed vs planned.
  Public NSFC **policy/training decks** are dense administrative material and
  often describe superseded annual rules — learn layout/structure from them only,
  never their policy numbers.

### Doctoral defense

- State the research questions early; make the final summary answer them. Put the
  contribution map before chapter detail so the committee knows why each chapter
  exists.
- Multi-paper theses benefit from a repeated loop (question → method → decisive
  result → contribution) per paper/chapter, with one visual roadmap frame reused.
- One method or decisive comparison per page; derivations, extra ablations and
  instrument details belong in retrievable backup slides. Measure physical vs
  non-overlay slides rather than treating every PDF page as a spoken slide.
- Label completed, preliminary and future work; separate the candidate's own
  contribution from the group's/collaborators'. Keep a real limitations slide and
  a publications/artifacts slide (software packages, datasets, standards).
- Aspect ratio: real doctoral defense files are a mix of 16:9 and 4:3 (institution
  templates and Beamer default strongly influence this) — never override a
  university-required template with a generic 16:9 preference.

## 6. Quality checklist

- [ ] Correct genre identified (research conference oral vs keynote/tutorial vs
  NSFC formal application support vs internal rehearsal vs PhD final defense vs
  opening proposal); master's defenses never labeled as doctoral stats.
- [ ] Every substantive page has a checkable claim/decision and a visible basis.
- [ ] Questions, hypotheses, aims, evidence and conclusions visibly correspond.
- [ ] Formulas are native Office Math or clean aligned previews, symbols defined;
  three-line tables and axis units readable from the back of the room.
- [ ] Micrographs have scale bars; estimated quantities show uncertainty; prior
  literature figures vs own results are explicitly marked with sources.
- [ ] Funding decks distinguish official current-year rules from mock-review
  choices; lump-sum vs budget-based handling correct; AI compliance guardrails
  stated without promising formal-submission prose generation.
- [ ] Native chart/table exports (if enabled) verified after PowerPoint rendering.

## 7. Evidence and limits

This skill is calibrated on a public, convenience sample skewed toward English
STEM, CS/systems conferences (including USENIX), GitHub and OSF; see
`academic-corpus-calibration.md` for exact group counts, source independence,
license tiers, measured ranges and what was deliberately not measured. Chinese
doctoral defenses and verified original NSFC panel-review decks remain scarce in
public sources — this skill says so plainly and never substitutes commercial
PPT templates or training lectures as "real NSFC defense decks".
