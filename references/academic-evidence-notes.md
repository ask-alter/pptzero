---
description: Page-verified evidence notes for representative decks in the v4 corpus (IDs match academic-corpus-catalog.csv).
---

# Academic Evidence Notes (v4)

Every `ID` below is an exact row in `references/academic-corpus-catalog.csv`
(search by `id` for `sha256`, `source_url`, licence tier, format and metrics).
Observations describe page structure and measured text/image/object counts; they
are **not** claims that a deck caused an acceptance or funding outcome. Raw third-
party files are not redistributed here.

## 1. Conference research talks — sparse math, sparse figures and repeated navigation

- **`prior-0164`** — NeurIPS 2020 paper talk, *A Matrix Chernoff Bound for Markov Chains…*
  (PPTX, author homepage public file; 17 slides, 16:9, mean 11.9 / median 8 word
  units/slide, large-image page share 35%, **native OMML math on 12 of 17 slides**,
  0 native tables). Shows a modern native-equation deck can be extremely sparse in
  text while carrying dense proof structure in editable equations.
- **`prior-0165`** — SIGMOD 2021 paper talk, *LightNE* (PPTX, 15 slides, 16:9; mean
  38.2 / median 25 word units/slide; **OMML on 5 slides**). Verified page indices:
  `Roadmap` repeats at **slides 2, 7 and 10** (each ~18–23 word units), splitting the
  talk into problem/background → design goal & co-design → evaluation. Slides **11
  and 12** share the identical title `Comparison to NetSMF and ProNE` with only
  **5 extracted word units each** (and slide 12 has 0 large raster images — its
  plot is vector-drawn). Lesson: repeated navigation + near-textless comparison
  plots work; bitmap-only counters undercount vector figures.
- **`usenix-osdi23-0211`** — USENIX OSDI 2023 talk (*TRIANGULATING* / Metal Languages;
  PDF, 113 physical pages, 16:9). Mean 16.6 / median 11 word units/page and **98%
  of pages contain a large image**, yet adjacent-page containment-85 overlap is
  **96.1%** and estimated non-overlay frames are **~64**. Sparse text and step
  overlays coexist; high page count here is animation state count, not 113 topics.
- **`usenix-atc23-0091`** — USENIX ATC 2023 *zpoline* talk (PDF, 16:9). **125
  physical pages → estimated 13 non-overlay content frames** (overlay share 91.8%).
  Repeated titles (`System Call`, `System Call Hook`) reflect progressive code/
  diagram reveal. Do not benchmark a 20-minute oral on its raw page count.
- **`usenix-osdi23-0225`** — USENIX OSDI 2023 *Karma* talk (PDF, 16:9). **164
  physical pages → estimated 22 non-overlay content frames** (inflation ~7.5×;
  mean ~52 word units per physical page because repeated overlay frames repeat
  the same text). Average words/physical page can look high purely from repeated
  overlay text — another reason we report overlay estimates alongside density.
- **`usenix-nsdi24-0137`** — USENIX NSDI 2024 *MegaScale* talk (PDF, **17 pages**,
  16:9; median 21 word units/page, 65% pages with large image, overlay share 0%).
  Counter-example to “conference talks need 30+ PDF pages”: a compact non-overlay
  17-page systems talk is a clean model for a short oral.
- **`prior-0167`** — *GLM：从大模型看AGI的发展* (native PPTX, **59 slides**, 16:9;
  mean 65.6 / median 48 word units/slide; 1 native table; author homepage public
  file). A Chinese invited/keynote-length report with wide page-density range
  (p2 has 6 word units; p8 has 147; p9 200). Use to distinguish a **59-page
  Chinese keynote** from a 12–15-minute conference oral.

## 2. Doctoral final defense (plus clearly labeled pre-defense auxiliary)

- **`prior-0170`** — *Aerial Object Detection* (PDF, **44 pages**, 16:9; mean 15.6 /
  median 4 word units/page, large-image page share 64%, overlay share 0%). Verified
  chapter loop: after framing `How can we adapt detection algorithms` (p2), the
  deck cycles through project blocks — e.g., **p11 project → p12 satellite
  detection → p13 methodology → p14 Results → p15 contributions**, and again
  **p17 project → p18 rgbd fusion → p19 Methodology → p20 results**. A page-verified
  example of binding a multi-project thesis into repeated cycles with sparse text.
- **`0383-1`** — *Universal Electromagnetic Response Relations* (PhD defense PDF,
  **21 pages**, 16:9; mean 59.4 / median 54 word units/page, 100% pages with large
  images, overlay share 0%). Compact 21-page defense: low physical page count and
  substantial on-page notation coexist. Evidence of range, not a quota.
- **`0101-1`** — *Technological Innovation, Institutional Dynamics…* (PhD defense
  Beamer PDF, **32 pages**, 16:9; mean 64.9 / median 79.5 word units/page, low
  large-raster share ~6% because charts/equations are vector-drawn; median title
  ~42.5 chars with claim-like headings such as “Three goals of the transition pull
  against one another”). Formal-argument text + claim headings + vector diagrams.
- **`0007-2`** — Chinese PhD defense *Netflix Prize 中的协同过滤算法* (native PPTX,
  **53 slides**, 4:3; mean 118.5 / median 115 word units/slide, **6 native tables**).
  Verified section structure: p2 `目录`, p3 `Part I：背景介绍`, p11
  `Part II：协同过滤（Collaborative Filtering）模型` — consistent `Part X` section
  breadcrumb, but many dense text pages (e.g., p4 198, p5 253 word units).
  Learn the breadcrumb and native tables; do not imitate the text density.
- **`0187-1`** — Chinese PhD defense *紧致 Calabi-Yau 三维流形的涌现几何* (PDF,
  **51 pages**, 4:3; mean 247.4 / median 233 word units/page, 0% large raster
  images — mathematics is vector/Beamer typeset; adjacent overlay share 16%,
  estimated non-overlay pages ~43). Short labels (`概述`, `Witten 猜想/Kontsevich 定理`,
  `镜像对称`). Shows why “raster images/page = 0” does not mean an empty visual slide.
- **Auxiliary only — `0493-2`** (`retention_tier=auxiliary`, group
  `phd_pre_or_proposal`): Chinese **预答辩** native PPTX (*上海大学…小样本约束下…材料
  特征增强研究*, **22 slides**, 16:9; mean 183 / median 166.5 word units/slide,
  91% pages with large images). Included as a materials-science pre-defense layout
  reference (research background → overall framework → numbered sub-studies
  一、1.1/1.2 → 二), **explicitly excluded** from formal PhD final-defense medians.

## 3. NSFC-related materials (never conflate experience, policy and rules)

- **`prior-0157`** — 王斌（北大公卫基金交流）《如何系统准备国自然青年&面上基金？》
  (`nsfc_experience`, PDF, **40 pages**). Page flow: 基金申请经历 (p2) → 系统准备
  (p3–4) → 确定方向（关键） (p6–7) → 进度/系统梳理文献 (p8–10) → 摘要/意义/
  研究背景~科学问题/目标 (p11–15). Slide 11 (`摘要`) extracts ~**406 word units**
  — an annotated example-dissection slide typical of experience lectures. Learn
  the preparation timeline and question-based narrative, not the dense screen.
- **Other verified experience lectures** (`nsfc_experience`, n=8): `prior-0153`
  (陈鹏鹤, 青年项目选题讨论, 12 pp), `prior-0154` (高明 NSFC F0701 申请经验, 20 pp),
  `prior-0156` (陈大方 基金申报选题, 11 pp), `prior-0159` (戴凌龙 个人申请心得,
  16 pp), `prior-0180` (傅大伟 申请经验 native PPTX, 20 pp), `prior-0181`
  (倪振华 申请经验交流, 11 pp), `nsfc_exp_bnu-009` (黄昌勤 申报体会, 55 pp).
  Group median 18 pages (range 11–55), mean-word-unit median 80.71/page.
- **Policy / form-filling training** (`nsfc_policy_training`, n=10): spans 2006–2025
  (e.g., `prior-0182` 2006 联络网报告 70 pp; `prior-0188` 2011 培训 31 pp;
  `prior-0185` 2015 SEU 动员 native PPTX 57 pp; `prior-0183` 2018 注意事项 30 pp;
  `prior-0184` 2019 申报动员 91 pp; `prior-0155` 2021 布置 35 pp;
  `prior-0158` 同济 2025 注意事项 33 pp; `nsfc_policy_seu2025-022` 东南大学 2025
  培训 PDF 122 pp). Group median 40 pages, **mean word-unit median 141.2/page**
  and low overlay share. Policy content is year-specific and superseded — layout
  and checklist-structure reference only.
- **Official system manual** (`prior-0179`, `nsfc_official_manual`, auxiliary
  reference only): 14-page system-filling manual (219 word units/page), plus
  2026 official 《申请规定》 (15 pp, cited in `academic-source-registry.md`).

## 4. Anti-examples deliberately rejected during curation

These evaluated files are in the CSV with `exclude_reason` so users can verify
why naive GitHub/OSF keyword collection fails:

- `0047-1` / `0047-2` (`winggy/-SAR-`): ultra-high-resolution SAR recognition
  **project research reports** mentioning NSFC grant numbers on project slides —
  excluded from NSFC (`manual_review:not_nsfc_topic_sar_report`).
- `0458-1` / `0458-2` (`paper-to-deck` repo): **tool-generated sample outputs**
  (6-page generic outline of *Attention Is All You Need*, exported as both PPTX
  and PDF) — excluded as generator output (`tool_or_generator_repo`).
- `0493-2` was **kept but demoted to auxiliary pre-defense** after filename
  inspection showed `预答辩`; pre-defenses never silently inflate final-defense medians.
- Course-code and teaching files (`CHBE 2900W` market research library course,
  `CHEM 6900` Intro to R, Dutch `Oefening` classroom slides) and NSFC PDF **body
  LaTeX templates** (`andy123t/nsfc-latex`, portrait pages) are all rejected.
