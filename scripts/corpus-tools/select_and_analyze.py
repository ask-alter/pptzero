#!/usr/bin/env python3
"""v2 content-verified classification, dedup, independence caps, language & stats."""
from __future__ import annotations
import collections, csv, hashlib, json, os, re, statistics, sys
from pathlib import Path

if len(sys.argv) < 3:
    raise SystemExit("Usage: python select_and_analyze.py <features.jsonl> <outdir> [overlay_metrics.json]")
INP = Path(sys.argv[1])
OUTDIR = Path(sys.argv[2]) if len(sys.argv) > 2 else INP.parent / "analysis"
OVL_PATH = Path(sys.argv[3]) if len(sys.argv) > 3 else None
OUTDIR.mkdir(parents=True, exist_ok=True)

rows = []
for l in INP.read_text(encoding="utf-8").split("\n"):
    if l.strip():
        try:
            rows.append(json.loads(l))
        except Exception:
            pass
# keep latest row per path (in case of re-extracted resilient rows appended later)
by_path = {}
for r in rows:
    by_path[r["path"]] = r
rows = list(by_path.values())

NSFC_RE = re.compile(r"国家自然科学基金|国自然|青年科学基金|面上项目|自然科学基金委|国家自科基金|\bnsfc\b", re.I)
NSFC_TOPIC_EXACT = re.compile(r"国家自然科学基金|国自然|青年科学基金|自然科学基金委|\bnsfc\b", re.I)
NSFC_EXP_RE = re.compile(r"经验交流|经验分享|申报体会|申请经验|写作经验|申请.*探讨|如何.*申请|如何系统准备|申请国家自然科学基金的|心得|申请体会", re.I)
NSFC_POLICY_RE = re.compile(r"注意事项|填报|限项|形式审查|形式审查|经费|预算|指南|申报动员|布置会|管理办法|资助体系|政策|联络网会议|申报动员会|资助与管理概况", re.I)
NSFC_MANUAL_RE = re.compile(r"如何填报项目申请书|项目申请人、?负责人使用手册|信息系统使用手册", re.I)
GRANT_INTL_RE = re.compile(r"\berc\b|\bnih\b|nsf career|grant (?:proposal|pitch)|research grant|funding proposal|proposal pitch", re.I)

PHD_CUE_RE = re.compile(r"\bph\.?\s?d\.?\b|doctor of philosophy|doctoral\s+(?:candidate|thesis|dissertation|defense)|博士", re.I)
# Strict defense EVENT context (bare 'dissertation' is degree, not an event)
DEF_EVENT_RE = re.compile(r"defen[cs]e|defence|答辩|viva voce|\bviva\b", re.I)
PROPOSAL_RE = re.compile(r"开题报告|开题答辩|proposal defense|thesis proposal|dissertation proposal|research proposal|开题", re.I)
MASTER_RE = re.compile(r"\bmaster'?s?\b|\bm\.?sc\.?\b|\bm\.?phil\.?\b|硕士", re.I)
PROGRESS_RE = re.compile(r"中期答辩|中期考核|中期汇报|mid-?term review", re.I)

TUTORIAL_RE = re.compile(r"\btutorial\b|workshop|教程|讲习班|短课程", re.I)
CEREMONY_RE = re.compile(r"opening ceremony|开幕式|closing ceremony|颁奖典礼|award ceremony", re.I)
GROUP_MEET_RE = re.compile(r"journal club|reading group|组会|文献汇报|论文分享会|paper discussion|reading club", re.I)
COURSE_RE = re.compile(r"lecture\s+\d|lecture notes|learning objectives|course slides|syllabus|homework|assignment|coursework|teaching material|第[一二三四五六七八九十\d]{1,3}[讲章]|教学课件|课程讲义|课程习题", re.I)
BIZ_RE = re.compile(r"product management|sales pitch|marketing strategy|\bokr\b|business review|career advice|团队管理培训|述职报告|年度工作总结|tools that statisticians", re.I)
BEAMER_THEME_RE = re.compile(r"beamer\s+(?:template|theme)|powerpoint\s+template|ppt\s+模板|beamer模板", re.I)

COURSE_CODE_RE = re.compile(r"\b[A-Z]{2,5}\s*\d{3,4}[A-Z]{0,2}\b")
CODING_TUT_RE = re.compile(r"python data types|what are data types|introduction to r\b|getting started (?:with|learning)|learn how to code|how to get started learning how to code|follow along.*getting started|how to give a talk|presentation skills workshop", re.I)
LIBRARY_LIT_RE = re.compile(r"science and engineering library team|finding market research information|information literacy|library instruction", re.I)
DUTCH_CLASS_RE = re.compile(r"\bOefening\b|in je groepje|constructdefinities", re.I)
STUDENT_REPORT_RE = re.compile(r"\bCHAPTER\s+1\b.{0,40}\b1\.1\b|Job Recommendation System with Candidate Evaluation", re.I)
META_WKSP_RE = re.compile(r"group discussion outputs|public scholarship|what is public scholarship|common malpractices|automatic generation of a slide show from text", re.I)
NON_ASCII_GARBLED = re.compile(r"ゴ|雲|絅|㣐|垷|㘗")

TOOL_REPO_RE = re.compile(r"paper-to-deck|paper2slides|slidespawn|auto-?ppt|ppt-master|skill-kit|slide-?generator|presentation-?generator|deckgen|pptgen|pptx-skill|claude.*ppt|codex.*ppt|htmltoslides|html-to-slides|/aappt\b|(^|/)aappt$", re.I)
EN_STOP = re.compile(r"\b(the|and|of|for|to|in|with|that|is|are|this|from|our|we|on|by)\b", re.I)
LATIN_WORD = re.compile(r"[A-Za-z]+")


LANG_MARKERS = {
    "en": ["the", "and", "of", "to", "in", "for", "with", "that", "is", "are", "from", "on", "this", "our", "by", "as"],
    "fr": ["le", "la", "les", "des", "et", "dans", "pour", "avec", "une", "sur", "qui", "pas", "est", "nous", "aux", "ces"],
    "de": ["der", "die", "das", "und", "für", "mit", "von", "zu", "im", "in", "ein", "eine", "ist", "sich", "auf", "nicht"],
    "pt": ["o", "a", "os", "as", "de", "do", "da", "dos", "das", "para", "com", "que", "em", "um", "uma", "não", "por", "mais"],
    "es": ["el", "la", "los", "las", "del", "de", "para", "con", "que", "en", "un", "una", "por", "más", "como", "sus"],
    "it": ["il", "lo", "la", "gli", "le", "di", "del", "della", "per", "con", "che", "in", "un", "una", "non", "come", "dei"],
}


def lang_of(r):
    cs = r.get("cjk_share", 0)
    if cs >= 0.25:
        return "zh"
    if cs >= 0.08:
        return "mixed"
    txt = re.sub(r"P\d{3}:", " ", r.get("text_sample") or "")[:4500].lower()
    toks = re.findall(r"[a-zàâçéèêëîïôûùüÿñæœß]+", txt)
    if len(toks) < 12:
        return "latin_script"
    scores = {}
    for lg, ws in LANG_MARKERS.items():
        wset = set(ws)
        scores[lg] = sum(1 for x in toks if x in wset) / len(toks)
    best = max(scores, key=scores.get)
    if best != "en" and scores[best] > max(0.04, scores["en"] * 1.5):
        return "non_en_latin"
    return "en" if scores["en"] >= 0.025 or best == "en" else "latin_script"


def rights_of(lic):
    s = str(lic or "")
    if re.search(r"cc-|cc0|by-sa|by-nc|\bMIT\b|\bApache\b|BSD|GPL|public domain|ODbL|open", s, re.I) and "NO_LICENSE" not in s and "no license" not in s.lower():
        return "open_license"
    return "no_explicit_or_no_license"


def text_shingles(r) -> set[str]:
    # shingles from body sample lines (first 2 lines per page for up to 25 pages) -> catches cross-format near-dups
    lines = [x for x in (r.get("text_sample") or "").split("\n") if x.strip()]
    toks = re.findall(r"[a-z0-9\u3400-\u9fff]{2,}", " ".join(lines).lower())
    grams = set()
    for i in range(max(0, len(toks) - 4)):
        grams.add(hashlib.md5(" ".join(toks[i:i + 4]).encode()).hexdigest()[:8])
    return grams


def classify(r):
    hint = r.get("category_hint") or "conference"
    origin = r.get("origin") or ""
    pages = r.get("pages") or 0
    desc = r.get("description") or ""
    node_title = r.get("node_title") or ""
    repo_path = r.get("repo_path") or r.get("filename_hint") or ""
    repo = r.get("repo") or ""
    titles = r.get("titles") or []
    fname = Path(repo_path).name
    cover_txt = "\n".join(titles[:4]) + "\n" + (r.get("text_sample") or "")[:1200]
    first_txt = "\n".join(titles[:10]) + "\n" + (r.get("text_sample") or "")[:3500]
    orig_fn = Path(r.get("orig_path") or r["path"]).name
    meta_txt = f"{repo} {desc} {node_title} {fname} {orig_fn} {hint}"

    if r.get("status") != "ok":
        return None, "", "", f"extract_error:{str(r.get('error',''))[:60]}"
    if TOOL_REPO_RE.search(repo) and origin != "nsfc_university_web":
        return None, "", "", "tool_or_generator_repo"
    if pages < 5:
        return None, "", "", "fewer_than_5_pages"
    if (r.get("slide_ratio") or 0) < 1.2 or (r.get("landscape_page_share") or 0) < 0.8:
        return None, "", "", "portrait_or_not_slides"
    if r.get("cover_template_title"):
        return None, "", "", "template_title_on_cover"
    if r.get("placeholder_ratio", 0) >= 0.08 or (pages <= 9 and r.get("placeholder_like_slides", 0) >= 1) or r.get("placeholder_like_slides", 0) >= 3:
        return None, "", "", f"placeholder_like_deck({r.get('placeholder_like_slides')}/{pages})"
    if (r.get("median_words_per_page") or 0) < 4 and (r.get("pages_with_large_image_share") or 0) < 0.35:
        return None, "", "", "too_little_extractable_text"
    if BEAMER_THEME_RE.search(cover_txt[:500]) and not re.search(r"defen[cs]e|答辩", cover_txt[:300], re.I):
        return None, "", "", "beamer_theme_or_template_demo"
    if re.search(r"/(templates?|beamer-templates?)/", repo_path.lower()):
        return None, "", "", "inside_template_directory"

    lang = lang_of(r)

    # Non-target course/tutorial/training signals (generalizable rules)
    if hint != "nsfc":
        if COURSE_CODE_RE.search("\n".join(titles[:3])[:300]) and "usenix" not in origin.lower():
            return None, "", "", "not_target:university_course_code"
        if CODING_TUT_RE.search(first_txt[:1200]) or LIBRARY_LIT_RE.search(first_txt[:900]) or META_WKSP_RE.search(first_txt[:1200]):
            return None, "", "", "not_target:software_tutorial_or_library_or_meta_workshop"
        if DUTCH_CLASS_RE.search(first_txt[:1500]):
            return None, "", "", "not_target:dutch_classroom_exercise"
        if STUDENT_REPORT_RE.search(" ".join(titles[:4])):
            return None, "", "", "not_target:student_chapter_report_format"

    # 1. NSFC: must be topic, not funding acknowledgment only
    nsfc_title_hit = bool(NSFC_TOPIC_EXACT.search("\n".join(titles[:4]))) or bool(NSFC_TOPIC_EXACT.search(fname)) or bool(NSFC_TOPIC_EXACT.search(desc[:120]))
    # count occurrences in text_sample excluding simple funding grant lines
    nsfc_mentions = len(NSFC_TOPIC_EXACT.findall(r.get("text_sample") or ""))
    has_nsfc_topic = nsfc_title_hit or (nsfc_mentions >= 4 and lang in ("zh", "mixed"))
    if has_nsfc_topic:
        if NSFC_MANUAL_RE.search(first_txt[:800]) or origin == "nsfc_official_manual" or "使用手册" in cover_txt[:200]:
            return "nsfc_official_manual", "nsfc_official_manual", "reference", ""
        if pages < 8:
            return None, "", "", "nsfc_too_short_or_fragment"
        ctx_for_sub = first_txt[:2200] + " " + (r.get("filename_hint") or "") + " " + Path(r.get("orig_path") or r["path"]).name
        if re.search(r"结题汇报|进展报告|中期检查|结题验收", cover_txt[:500]) and "申请" not in cover_txt[:200]:
            return "nsfc_progress_review", "nsfc_progress_review", "other", ""
        if NSFC_EXP_RE.search(ctx_for_sub) and not re.search(r"201\d年|202[0-5]年.*(?:注意事项|申报动员|布置会|申请与结题|管理信息系统)", ctx_for_sub[:600]):
            return "nsfc_experience", "nsfc_experience", "experience", ""
        return "nsfc_policy_training", "nsfc_policy_training", "policy", ""

    if GRANT_INTL_RE.search(meta_txt) or (hint == "nsfc" and GRANT_INTL_RE.search(first_txt) and lang == "en"):
        if pages >= 8:
            return "grant_pitch_intl", "grant_pitch_intl", "intl_grant", ""
        return None, "", "", "grant_pitch_too_short"

    # 2. PhD defense / other-degree / proposal
    phd_sig = bool(PHD_CUE_RE.search(cover_txt + " " + meta_txt)) or (lang == "en" and bool(re.search(r"\bdissertation\b", cover_txt[:1200], re.I)) and bool(re.search(r"university|department", cover_txt[:1500], re.I)))
    has_def_ctx = bool(DEF_EVENT_RE.search(cover_txt[:1600] + " " + repo + " " + desc + " " + fname + " " + node_title))
    is_prop = bool(PROPOSAL_RE.search(cover_txt[:900])) and not re.search(r"毕业答辩|学位论文答辩|dissertation defense|doctoral defense|final defense|thesis defense", cover_txt[:900], re.I)
    is_prog = bool(PROGRESS_RE.search(cover_txt[:900]))

    if hint == "defense" and not has_def_ctx:
        return None, "", "", "defense_hint_without_defense_context"

    if phd_sig and has_def_ctx:
        if pages < 12:
            return None, "", "", "defense_under_12_pages"
        if is_prog:
            return "phd_pre_or_proposal", "phd_progress_defense", "progress", ""
        repo_name = repo.split("/")[-1]
        pre_cover = bool(re.search(r"开题报告|开题答辩|预答辩|proposal defense|proposal defence|thesis proposal|dissertation proposal|research proposal\b", cover_txt[:700], re.I)) and not re.search(r"毕业答辩|学位论文答辩|dissertation defense|final defense|thesis defense", cover_txt[:700], re.I)
        pre_meta = bool(re.search(r"proposal|research[-_ ]plan|预答辩|pre[-_ ]?defen[cs]e", repo_name + " " + fname, re.I))
        is_pre_or_plan = pre_cover or pre_meta
        if is_prop or is_pre_or_plan:
            return "phd_pre_or_proposal", "phd_proposal_or_pre_defense", "proposal_or_pre", ""
        # master explicitly dominant cover and no doctoral cue -> other degree
        return "phd_defense", "phd_defense", "phd_final", ""

    if has_def_ctx and (MASTER_RE.search(cover_txt + " " + meta_txt) or hint == "defense"):
        if is_prop:
            return "proposal_defense", "proposal_defense", "proposal", ""
        if pages >= 10:
            return "other_degree_defense", "other_degree_defense", "master_or_unknown", ""
        return None, "", "", "other_defense_under_10_pages"

    # 3. Conference
    if TUTORIAL_RE.search(cover_txt[:600] + " " + repo_path + " " + desc + " " + node_title):
        if pages >= 8:
            return "conference_tutorial", "conference_tutorial_or_workshop", "tutorial", ""
        return None, "", "", "tutorial_too_short"
    if CEREMONY_RE.search(cover_txt[:400] + " " + repo_path + " " + node_title):
        return "conference_ceremony", "conference_ceremony", "ceremony", ""
    if GROUP_MEET_RE.search(cover_txt[:500] + " " + meta_txt):
        if pages >= 8:
            return "group_meeting_seminar", "group_meeting_or_journal_club", "seminar", ""
        return None, "", "", "group_meeting_too_short"
    if BIZ_RE.search(cover_txt[:500] + " " + meta_txt):
        return None, "", "", "not_target:business_career_management"
    if COURSE_RE.search(first_txt[:2000] + " " + meta_txt):
        return None, "", "", "not_target:course_or_lecture"
    # OSF lecture-series style nodes (multiple parts with same title prefix)
    if re.search(r"lecture|course|teaching", node_title, re.I):
        return None, "", "", "not_target:osf_course_lecture_node"

    research_sig = (
        origin == "usenix_official"
        or re.search(r"neurips|cvpr|icml|iclr|icassp|\bacl\b|emnlp|naacl|sigmod|vldb|kdd|icde|osdi|atc\d\d|nsdi|sosp|eurosys|chi\b|uist|cscw|siggraph|aps march|acs national|ieee|acm\b|conference talk|paper presentation|oral presentation|invited talk|keynote|invited speaker|学术会议|会议报告|会议口头", meta_txt + " " + first_txt[:800], re.I)
        or (hint == "conference" and re.search(r"talk|presentation|slides|报告|汇报|学术", fname + " " + desc + " " + node_title, re.I))
    )
    if research_sig:
        if pages < 8:
            return None, "", "", "conference_research_under_8_pages"
        return "conference_research", "conference_research", "conference", ""
    return None, "", "", "not_clearly_target_genre"


# Manual overrides from human review
manual_overrides = {
    "prior-0153": {"force_group": "nsfc_experience", "force_subgroup": "nsfc_experience"},
    "prior-0154": {"force_group": "nsfc_experience", "force_subgroup": "nsfc_experience"},
    "prior-0156": {"force_group": "nsfc_experience", "force_subgroup": "nsfc_experience"},
    "prior-0157": {"force_group": "nsfc_experience", "force_subgroup": "nsfc_experience"},
    "prior-0159": {"force_group": "nsfc_experience", "force_subgroup": "nsfc_experience"},
    "prior-0180": {"force_group": "nsfc_experience", "force_subgroup": "nsfc_experience"},
    "prior-0181": {"force_group": "nsfc_experience", "force_subgroup": "nsfc_experience"},
    "nsfc_exp_bnu-009": {"force_group": "nsfc_experience", "force_subgroup": "nsfc_experience"},
    "prior-0155": {"force_group": "nsfc_policy_training", "force_subgroup": "nsfc_policy_training"},
    "prior-0158": {"force_group": "nsfc_policy_training", "force_subgroup": "nsfc_policy_training"},
    "prior-0182": {"force_group": "nsfc_policy_training", "force_subgroup": "nsfc_policy_training"},
    "prior-0183": {"force_group": "nsfc_policy_training", "force_subgroup": "nsfc_policy_training"},
    "prior-0184": {"force_group": "nsfc_policy_training", "force_subgroup": "nsfc_policy_training"},
    "prior-0185": {"force_group": "nsfc_policy_training", "force_subgroup": "nsfc_policy_training"},
    "prior-0186": {"force_group": "nsfc_policy_training", "force_subgroup": "nsfc_policy_training"},
    "prior-0187": {"force_group": "nsfc_policy_training", "force_subgroup": "nsfc_policy_training"},
    "prior-0188": {"force_group": "nsfc_policy_training", "force_subgroup": "nsfc_policy_training"},
    "nsfc_policy_seu2025-022": {"force_group": "nsfc_policy_training", "force_subgroup": "nsfc_policy_training"},
    "prior-0179": {"force_group": "nsfc_official_manual", "force_subgroup": "nsfc_official_manual"},
    "0047-1": {"force_exclude": True, "reason": "manual_review:not_nsfc_topic_sar_report"},
    "0047-2": {"force_exclude": True, "reason": "manual_review:not_nsfc_topic_sar_report"},
    "0025_a8ehk_5": {"force_exclude": True, "reason": "manual_review:librarian_guide_not_defense"},
    "0280-1": {"force_exclude": True, "reason": "manual_review:career_tools_talk"},
    "0100_nr4ca_1": {"force_exclude": True, "reason": "manual_review:pedagogy_game_talk"},
    "0073_bfc7z_1": {"force_exclude": True, "reason": "manual_review:undergrad_course_lecture"},
    "0104-1": {"force_exclude": True, "reason": "manual_review:tool_demo_deck"},
    "0174-2": {"force_exclude": True, "reason": "manual_review:industry_compliance_sponsor_talk"},
    "0045-1": {"force_exclude": True, "reason": "manual_review:js_dev_community_meetup"},
    "0107_95ycg_3": {"force_exclude": True, "reason": "manual_review:data_repository_webinar_not_research_talk"},
    "0150_nkzs4_1": {"force_exclude": True, "reason": "manual_review:open_science_policy_talk"},
    "0522-1": {"force_exclude": True, "reason": "manual_review:career_imposter_talk"},
    "0348-1": {"force_exclude": True, "reason": "manual_review:student_chapter_talk"},
    "0042_xtdfu_3": {"force_exclude": True, "reason": "manual_review:dutch_patient_case_teaching"},
    "0028_4g8dz_1": {"force_exclude": True, "reason": "manual_review:dutch_app_class_slides"},
    "0149_n7bgy_5": {"force_exclude": True, "reason": "manual_review:nonce_word_fragments_only"},
    "0615-1": {"force_exclude": True, "reason": "manual_review:single_char_test_slide"},
    "0290-2": {"force_exclude": True, "reason": "manual_review:general_ml_lecture_style"},
    "0096-2": {"force_exclude": True, "reason": "manual_review:industry_ruby_talk"},
    "prior-0020": {"force_exclude": True, "reason": "manual_review:industry_devops_talk"},
    "0323-1": {"force_exclude": True, "reason": "manual_review:academic_milestone_proposal_not_final_defense"},
    "0323-2": {"force_exclude": True, "reason": "manual_review:academic_milestone_proposal_not_final_defense"},
}
# All manual review overrides are embedded above; selection is fully deterministic from --manifest/--outdir inputs.

for r in rows:
    g, sg, stg, ex = classify(r)
    r["auto_group_before_override"] = g
    ov = manual_overrides.get(r.get("id"))
    r["manual_reviewed"] = bool(ov)
    if ov:
        if ov.get("force_exclude"):
            g, ex = None, ov.get("reason", "manual_review_exclude")
        else:
            ok_struct = (r.get("status") == "ok" and (r.get("pages") or 0) >= 5
                         and (r.get("slide_ratio") or 0) >= 1.2 and (r.get("landscape_page_share") or 0) >= 0.8
                         and not r.get("cover_template_title") and r.get("placeholder_ratio", 0) < 0.15)
            if g is not None or ok_struct:
                g = ov.get("force_group", g)
                sg = ov.get("force_subgroup", sg)
                stg = ov.get("force_stage", stg)
                ex = ""
    r["group"] = g
    r["subgroup"] = sg
    r["stage_tag"] = stg
    r["exclude_reason_initial"] = ex if not g else ""
    r["language"] = lang_of(r)
    r["rights_tier"] = rights_of(r.get("license"))
    r["accepted"] = False

CORE_GROUPS = ["conference_research", "phd_defense", "nsfc_experience", "nsfc_policy_training"]

# Candidate pool for dedup: core + auxiliary non-excluded
pool = [r for r in rows if r["group"] and not r["exclude_reason_initial"]]
def prio(r):
    is_pptx = 1 if str(r["path"]).lower().endswith(".pptx") else 0
    lic = 1 if r["rights_tier"] == "open_license" else 0
    ov = 1 if r.get("manual_reviewed") else 0
    return (-ov, -is_pptx, -lic, r.get("sha256", ""))

pool.sort(key=prio)

# Dedup A: same repo + same file stem (PPTX/PDF export pair)
by_stem = {}
no_stem_dups = []
for r in pool:
    repo = (r.get("repo") or "").lower()
    rp = r.get("repo_path") or ""
    if repo and rp:
        key = (repo, Path(rp).stem.lower())
        if key in by_stem:
            r["group_before_dedup"] = r["group"]
            r["exclude_reason_final"] = "duplicate_pptx_pdf_export_pair"
            r["duplicate_of"] = by_stem[key]["id"]
            no_stem_dups.append(r)
            continue
        by_stem[key] = r
    no_stem_dups_pass = r  # keep reference

pool_a = [r for r in pool if not r.get("exclude_reason_final")]

# Dedup B: SHA256
by_sha, pool_b, sha_dups = {}, [], []
for r in pool_a:
    s = r["sha256"]
    if s in by_sha:
        r["exclude_reason_final"] = "duplicate_sha256"
        r["duplicate_of"] = by_sha[s]
        sha_dups.append(r)
    else:
        by_sha[s] = r["id"]
        pool_b.append(r)

# Dedup C: body shingle Jaccard >= 0.66
sh_sets = {i: text_shingles(r) for i, r in enumerate(pool_b)}
inv = collections.defaultdict(list)
for i, ss in sh_sets.items():
    for sh in ss:
        inv[sh].append(i)
cluster_rep = {}
for i in range(len(pool_b)):
    if i in cluster_rep:
        continue
    si = sh_sets[i]
    if len(si) < 8:
        continue
    cands = collections.Counter()
    for sh in si:
        lst = inv[sh]
        if len(lst) <= 60:
            for j in lst:
                if j > i and j not in cluster_rep:
                    cands[j] += 1
    for j, shared in cands.items():
        if shared < 8:
            continue
        sj = sh_sets[j]
        if not sj:
            continue
        jac = len(si & sj) / len(si | sj)
        # also require close page counts for cross-format or same title to avoid merging distinct talks with shared intro slides
        pi, pj = pool_b[i].get("pages", 0), pool_b[j].get("pages", 0)
        close_pages = abs(pi - pj) <= max(3, 0.15 * max(pi, pj))
        t1 = set(re.sub(r"\W+", " ", x.lower()).strip() for x in (pool_b[i].get("titles") or [])[:20] if len(x) > 2)
        t2 = set(re.sub(r"\W+", " ", x.lower()).strip() for x in (pool_b[j].get("titles") or [])[:20] if len(x) > 2)
        tjac = len(t1 & t2) / len(t1 | t2) if (t1 and t2) else 0
        if (jac >= 0.66 and (close_pages or jac >= 0.85)) or (tjac >= 0.72 and len(t1 & t2) >= 5 and close_pages):
            cluster_rep[j] = pool_b[i]["id"]
            pool_b[j]["exclude_reason_final"] = f"near_duplicate_jaccard={jac:.2f}"
            pool_b[j]["group_before_dedup"] = pool_b[j]["group"]
            pool_b[j]["duplicate_of"] = pool_b[i]["id"]
            pool_b[j]["group"] = None

# Cap for source independence
cap_counts = collections.defaultdict(collections.Counter)
kept_core, kept_aux, capped_out = [], [], []
for r in sorted([x for x in pool_b if not x.get("exclude_reason_final") and x.get("group")], key=lambda x: (prio(x), x["id"])):
    g = r["group"]
    origin = r.get("origin", "")
    is_core = g in CORE_GROUPS
    # independence caps for both core and aux buckets
    if origin in ("github_codeload", "github_wave2"):
        repo = (r.get("repo") or "").lower()
        owner = (r.get("owner") or "").lower()
        max_r = 2 if is_core else 1
        max_o = 3 if is_core else 2
        if cap_counts[g][("repo", repo)] >= max_r:
            r["exclude_reason_final"] = "source_cap_max_per_repo"
            r["group_before_cap"] = g; r["group"] = None
            capped_out.append(r); continue
        if cap_counts[g][("owner", owner)] >= max_o:
            r["exclude_reason_final"] = "source_cap_max_per_owner"
            r["group_before_cap"] = g; r["group"] = None
            capped_out.append(r); continue
        cap_counts[g][("repo", repo)] += 1
        cap_counts[g][("owner", owner)] += 1
    elif origin == "osf_live_api":
        guid = r.get("osf_guid")
        if cap_counts[g][("osf", guid)] >= 2:
            r["exclude_reason_final"] = "source_cap_max2_per_osf_node"
            r["group_before_cap"] = g; r["group"] = None
            capped_out.append(r); continue
        cap_counts[g][("osf", guid)] += 1
    if origin == "usenix_official":
        conf = r.get("conference", "usenix")
        if cap_counts[g][("usenix", conf)] >= 20:
            r["exclude_reason_final"] = "source_cap_usenix_per_conference"
            r["group_before_cap"] = g; r["group"] = None
            capped_out.append(r); continue
        cap_counts[g][("usenix", conf)] += 1
    r["accepted"] = is_core
    if is_core:
        kept_core.append(r)
    else:
        kept_aux.append(r)


def med(xs):
    return round(statistics.median(xs), 2) if xs else None


def summarize(group_rows):
    if not group_rows:
        return {"n": 0}
    pages = [r["pages"] for r in group_rows]
    wpm = [r["words_per_page"] for r in group_rows]
    med_wpm = [r["median_words_per_page"] for r in group_rows]
    img_pp = [r["pictures_per_page"] for r in group_rows]
    img_cov = [r["pages_with_large_image_share"] for r in group_rows]
    tlen = [r["median_title_chars"] for r in group_rows]
    rb_total = collections.Counter()
    for r in group_rows:
        rb_total.update(r.get("ratio_buckets") or {})
    rb_sum = sum(rb_total.values()) or 1
    srcs = set()
    for r in group_rows:
        if r.get("repo"): srcs.add("gh:" + r["repo"])
        elif r.get("osf_guid"): srcs.add("osf:" + r["osf_guid"])
        else: srcs.add(r.get("source_url") or r.get("orig_path") or r["id"])
    owners = set(r.get("owner", "").lower() for r in group_rows if r.get("owner"))
    fnts = collections.Counter()
    for r in group_rows:
        for name, cnt in (r.get("font_names_top") or [])[:5]:
            fnts[str(name).lower()] += int(cnt)
    return {
        "n": len(group_rows), "distinct_sources": len(srcs),
        "distinct_github_owners": len(owners) if owners else None,
        "pptx": sum(str(r["path"]).lower().endswith(".pptx") for r in group_rows),
        "pdf": sum(str(r["path"]).lower().endswith(".pdf") for r in group_rows),
        "lang": dict(collections.Counter(r["language"] for r in group_rows)),
        "rights": dict(collections.Counter(r["rights_tier"] for r in group_rows)),
        "pages_median": med(pages), "pages_min": min(pages), "pages_max": max(pages),
        "pages_iqr": [round(statistics.quantiles(pages, n=4)[0], 1), round(statistics.quantiles(pages, n=4)[2], 1)] if len(pages) >= 4 else None,
        "words_per_page_mean_median": med(wpm),
        "deck_median_words_per_page_median": med(med_wpm),
        "pictures_per_page_median": med(img_pp),
        "share_of_pages_with_large_image_median": round(statistics.median(img_cov), 3) if img_cov else None,
        "median_title_chars_median": med(tlen),
        "aspect_ratio_buckets_pct": {k: round(100 * v / rb_sum, 1) for k, v in sorted(rb_total.items())},
        "top_fonts_by_span_count": fnts.most_common(8),
    }


group_rows_map = collections.defaultdict(list)
for r in kept_core + kept_aux:
    group_rows_map[r["group"]].append(r)
# dedup capped_out from auxiliary display by mapping only kept_core/kept_aux

stats = {g: summarize(rs) for g, rs in sorted(group_rows_map.items())}
stats["_totals"] = {
    "input_feature_file_sha256": __import__("hashlib").sha256(INP.read_bytes()).hexdigest(),
    "feature_rows_extracted": len(rows),
    "accepted_core_total": len(kept_core),
    "aux_retained_total": len(kept_aux),
}
for base_g in CORE_GROUPS[:2]:
    for lg in ("zh", "en", "mixed", "non_en_latin"):
        sub = [r for r in group_rows_map.get(base_g, []) if r["language"] == lg]
        if sub:
            stats[f"{base_g}__{lg}"] = summarize(sub)

# write internal path map for overlay script restriction (not shipped with absolute paths)
(OUTDIR / "retained_paths_map.json").write_text(json.dumps({r["id"]: r["path"] for r in kept_core + kept_aux}, ensure_ascii=False, indent=1), encoding="utf-8")
(OUTDIR / "stats.json").write_text(json.dumps(stats, ensure_ascii=False, indent=2), encoding="utf-8")

# Full catalog: every extracted path once
final_status = {}
for r in kept_core + kept_aux:
    final_status[r["path"]] = (r["group"], "", "", r)
for r in capped_out + sha_dups + no_stem_dups:
    final_status[r["path"]] = ("", "", "", r)
# dedup by path for rejected list
rejected_extra = {}
for r in rows:
    if r["path"] not in final_status:
        rejected_extra[r["path"]] = r

cat_out = []
seen_csv_paths = set()
core_paths_set = set(r["path"] for r in kept_core)
for r in kept_core + kept_aux:
    seen_csv_paths.add(r["path"])
    cat_out.append((r, r["path"] in core_paths_set, r["group"], ""))
for r in capped_out:
    if r["path"] not in seen_csv_paths:
        seen_csv_paths.add(r["path"])
        cat_out.append((r, False, r.get("group_before_cap", ""), r.get("exclude_reason_final", "source_cap")))
for r in rows:
    if r["path"] in seen_csv_paths:
        continue
    seen_csv_paths.add(r["path"])
    ex = r.get("exclude_reason_final") or r.get("exclude_reason_initial") or "deduplicated_or_rejected"
    cat_out.append((r, False, r.get("group_before_cap") or r.get("group_before_dedup") or r.get("group") or "", ex))

cat_out.sort(key=lambda x: (not x[1], x[0].get("group") or x[0].get("subgroup") or "", x[0]["id"]))
ov_data = {}
csv_rows = []
for r, acc, grp_label, ex in cat_out:
    om = ov_data.get(r["path"], {})
    tier = "core" if acc else ("auxiliary" if (r.get("group") and not ex and r in kept_aux) else "excluded")
    csv_rows.append({
        "id": r["id"], "retention_tier": tier, "accepted": acc, "group": (r.get("group") or "") if tier in ("core", "auxiliary") else "", "pre_cap_or_auto_group": grp_label,
        "subgroup": r.get("subgroup") or "", "stage_tag": r.get("stage_tag") or "",
        "exclude_reason": ex if not acc else "",
        "language": r.get("language"), "pages": r.get("pages"), "slide_ratio": r.get("slide_ratio"),
        "words_per_page": round(r.get("words_per_page", 0), 2) if r.get("status") == "ok" else None,
        "median_words_per_page": r.get("median_words_per_page") if r.get("status") == "ok" else None,
        "pictures_per_page": round(r.get("pictures_per_page", 0), 2) if r.get("status") == "ok" else None,
        "placeholder_slides": r.get("placeholder_like_slides"),
        "sha256": r.get("sha256"), "rights_tier": r.get("rights_tier"), "license": r.get("license"),
        "origin": r.get("origin"), "repo": r.get("repo") or "", "owner": r.get("owner") or "",
        "source_url": r.get("source_url") or "", "ext": Path(r["path"]).suffix.lower(),
        "filename": Path(r["path"]).name, "manual_reviewed": r.get("manual_reviewed"),
        "overlay_adjacent_share": om.get("overlay_adjacent_containment85_share"),
        "estimated_non_overlay_pages": om.get("estimated_non_overlay_pages"),
        "titles_sample": " || ".join((r.get("titles") or [])[:3])[:180],
    })

with (OUTDIR / "catalog_full.csv").open("w", encoding="utf-8-sig", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(csv_rows[0].keys()))
    w.writeheader(); w.writerows(csv_rows)

slim = [{k: r.get(k) for k in ("id", "group", "language", "pages", "slide_ratio", "words_per_page", "median_words_per_page", "pictures_per_page", "pages_with_large_image_share", "median_title_chars", "origin", "repo", "source_url", "license", "titles", "ratio_buckets", "font_names_top", "font_sizes_top")} for r in kept_core + kept_aux]
(OUTDIR / "retained_slim.json").write_text(json.dumps(slim, ensure_ascii=False, indent=1), encoding="utf-8")

(OUTDIR / "stats.json").write_text(json.dumps(stats, ensure_ascii=False, indent=2), encoding="utf-8")
print("CORE accepted:", len(kept_core), "AUX retained:", len(kept_aux), "all catalog entries:", len(csv_rows))
for k in ("conference_research", "phd_defense", "nsfc_experience", "nsfc_policy_training",
          "phd_defense__zh", "phd_defense__en", "conference_research__zh", "conference_research__en",
          "conference_tutorial_or_workshop", "other_degree_defense", "proposal_defense",
          "grant_pitch_intl", "nsfc_official_manual", "group_meeting_or_journal_club"):
    if k in stats and stats[k].get("n"):
        s = stats[k]
        print(f"{k:<32} n={s['n']:>3} src={s['distinct_sources']:>3} pptx={s['pptx']:>2} p={s['pages_median']}[{s['pages_min']}-{s['pages_max']}] w/p={s['words_per_page_mean_median']} img_cov={s['share_of_pages_with_large_image_median']} lang={s['lang']} 16:9={s['aspect_ratio_buckets_pct'].get('16:9',0)}%")
